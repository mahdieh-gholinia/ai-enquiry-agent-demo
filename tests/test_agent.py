"""Behaviour tests: grounding, escalation, lead capture, handoff queue."""

from datetime import datetime, timedelta, timezone

from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.main import create_app
from app.models import Lead
from fastapi.testclient import TestClient


# ------------------------------------------------------------------ chat
def test_health(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"
    assert response.json()["knowledge_entries"] >= 10


def test_known_faq_answered_from_knowledge_base(client):
    response = client.post("/chat", json={"message": "Do you offer a free trial class?"})
    body = response.json()
    assert response.status_code == 200
    assert body["answered"] is True
    assert body["escalated"] is False
    assert body["matched_topic"] == "trial_class"
    assert "free 30-minute trial" in body["answer"]


def test_persian_question_gets_persian_answer(client):
    response = client.post("/chat", json={"message": "شهریه کلاس‌ها چقدر است؟"})
    body = response.json()
    assert body["answered"] is True
    assert body["language"] == "fa"
    assert body["matched_topic"] == "tuition"
    assert "۴۵ دلار" in body["answer"]


def test_approved_price_only_no_invented_discount(client):
    # The approved price list may be quoted; a discount must not be invented.
    price = client.post("/chat", json={"message": "How much is tuition?"}).json()
    assert price["answered"] is True
    assert "CAD 45" in price["answer"]

    discount = client.post(
        "/chat", json={"message": "Can you give me a 50% discount for three siblings?"}
    ).json()
    assert discount["answered"] is False
    assert discount["escalated"] is True


def test_unknown_question_escalates(client):
    response = client.post(
        "/chat",
        json={
            "message": "Do you sponsor work permits for teachers from abroad?",
            "name": "Sara",
            "contact": "sara@example.com",
        },
    )
    body = response.json()
    assert body["answered"] is False
    assert body["escalated"] is True
    assert body["reason"] == "low_confidence"
    assert body["escalation_id"] is not None


def test_sensitive_topic_refused_and_escalated(client):
    response = client.post(
        "/chat",
        json={"message": "My child has a fever and pain, what medicine should I give?"},
    )
    body = response.json()
    assert body["answered"] is False
    assert body["escalated"] is True
    assert body["reason"] == "sensitive_topic"


# ----------------------------------------------------------------- leads
def test_lead_capture_and_dedup(client):
    first = client.post(
        "/leads",
        json={
            "name": "Sara Ahmadi",
            "contact": "Sara@Example.com",
            "language": "fa",
            "topic": "trial_class",
            "preferred_time": "Weekday evenings Toronto time",
        },
    )
    assert first.status_code == 200
    assert first.json()["created"] is True
    lead_id = first.json()["lead"]["id"]

    # Same person, differently formatted contact: updates, not duplicates.
    second = client.post(
        "/leads",
        json={
            "name": "Sara Ahmadi",
            "contact": "sara@example.com",
            "language": "fa",
            "topic": "tuition",
            "preferred_time": "Saturday morning",
        },
    )
    body = second.json()
    assert body["created"] is False
    assert body["lead"]["id"] == lead_id
    assert body["lead"]["enquiry_count"] == 2
    assert body["lead"]["topic"] == "tuition"

    leads = client.get("/leads").json()
    assert len(leads) == 1


def test_phone_dedup_ignores_formatting(client):
    client.post("/leads", json={"name": "Reza", "contact": "+1 (416) 555-0100"})
    again = client.post("/leads", json={"name": "Reza", "contact": "14165550100"})
    assert again.json()["created"] is False
    assert len(client.get("/leads").json()) == 1


# -------------------------------------------------------------- handoffs
def test_handoff_queue_lists_escalations_and_new_leads(client):
    client.post("/chat", json={"message": "Do you offer summer camps in July?"})
    client.post(
        "/leads",
        json={"name": "Mina", "contact": "mina@example.com", "topic": "trial_class"},
    )

    queue = client.get("/handoffs").json()
    assert len(queue["escalations"]) == 1
    assert queue["escalations"][0]["status"] == "open"
    assert len(queue["new_leads"]) == 1
    assert queue["new_leads"][0]["name"] == "Mina"

    # Resolving removes it from the open queue.
    escalation_id = queue["escalations"][0]["id"]
    resolved = client.patch(f"/handoffs/{escalation_id}/resolve")
    assert resolved.json()["status"] == "resolved"
    assert client.get("/handoffs").json()["escalations"] == []


def test_overdue_follow_up_list(tmp_path):
    db_url = f"sqlite:///{tmp_path}/overdue.db"
    with TestClient(create_app(database_url=db_url)) as client:
        client.post("/leads", json={"name": "Fresh", "contact": "fresh@example.com"})
        stale = client.post(
            "/leads", json={"name": "Stale", "contact": "stale@example.com"}
        ).json()["lead"]

        # Age the stale lead past its follow-up deadline.
        engine = create_engine(db_url)
        with Session(engine) as session:
            lead = session.scalar(select(Lead).where(Lead.id == stale["id"]))
            lead.follow_up_due_at = datetime.now(timezone.utc) - timedelta(hours=2)
            session.commit()

        overdue = client.get("/leads/overdue").json()
        assert [item["name"] for item in overdue] == ["Stale"]

        # Once booked, it leaves the overdue list.
        client.patch(f"/leads/{stale['id']}", json={"status": "booked"})
        assert client.get("/leads/overdue").json() == []
