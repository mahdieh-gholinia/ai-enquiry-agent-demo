"""AI Enquiry Agent demo — FastAPI backend.

Grounded FAQ answering from approved content only, lead capture with
deduplication, and a human handoff queue. Runs fully offline by
default; see README.md for the safety model and pilot scope.
"""

import re
from datetime import datetime, timedelta, timezone

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session, sessionmaker

from .agent import EnquiryAgent
from .config import settings
from .knowledge import KNOWLEDGE_BASE
from .models import Base, ChatLog, Escalation, Lead, utcnow
from .schemas import (
    ChatRequest,
    ChatResponse,
    EscalationOut,
    HandoffQueue,
    LeadCreate,
    LeadCreateResponse,
    LeadOut,
    LeadStatusUpdate,
)


def normalize_contact(contact: str) -> str:
    """Dedup key: lowercased email, or digits-only phone number."""
    value = contact.strip().lower()
    if "@" in value:
        return value
    digits = re.sub(r"\D", "", value)
    return digits or value


def create_app(database_url: str | None = None) -> FastAPI:
    engine = create_engine(
        database_url or settings.database_url,
        connect_args={"check_same_thread": False}
        if (database_url or settings.database_url).startswith("sqlite")
        else {},
    )
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)
    agent = EnquiryAgent()

    app = FastAPI(
        title="AI Enquiry Agent Demo",
        description=(
            "Answers only from approved knowledge, captures leads, and "
            "escalates everything else to a human queue."
        ),
        version="0.1.0",
    )

    def get_db():
        db = SessionLocal()
        try:
            yield db
        finally:
            db.close()

    # ------------------------------------------------------------- meta
    @app.get("/health")
    def health():
        return {"status": "ok", "knowledge_entries": len(KNOWLEDGE_BASE)}

    @app.get("/knowledge")
    def knowledge():
        """Approved topics the agent is allowed to answer from."""
        return [
            {"id": e.id, "topic": e.topic, "language": e.language, "question": e.question}
            for e in KNOWLEDGE_BASE
        ]

    # ------------------------------------------------------------- chat
    @app.post("/chat", response_model=ChatResponse)
    def chat(payload: ChatRequest, db: Session = Depends(get_db)):
        result = agent.respond(payload.message, language=payload.language)

        escalation_id = None
        if result.escalated:
            escalation = Escalation(
                question=payload.message,
                reason=result.reason or "low_confidence",
                language=result.language,
                name=payload.name,
                contact=payload.contact,
                matched_topic=result.matched_entry.topic if result.matched_entry else None,
                confidence=result.confidence,
            )
            db.add(escalation)
            db.flush()
            escalation_id = escalation.id

        db.add(
            ChatLog(
                question=payload.message,
                language=result.language,
                answered=result.answered,
                matched_entry_id=result.matched_entry.id if result.matched_entry else None,
                confidence=result.confidence,
                escalated=result.escalated,
            )
        )
        db.commit()

        return ChatResponse(
            answer=result.answer,
            answered=result.answered,
            escalated=result.escalated,
            escalation_id=escalation_id,
            reason=result.reason,
            confidence=result.confidence,
            language=result.language,
            matched_topic=result.matched_entry.topic if result.matched_entry else None,
            matched_entry_id=result.matched_entry.id if result.matched_entry else None,
        )

    # ------------------------------------------------------------ leads
    @app.post("/leads", response_model=LeadCreateResponse)
    def create_lead(payload: LeadCreate, db: Session = Depends(get_db)):
        normalized = normalize_contact(payload.contact)
        existing = db.scalar(select(Lead).where(Lead.contact_normalized == normalized))
        if existing is not None:
            # Same person again: update, count, and re-arm follow-up.
            existing.name = payload.name or existing.name
            existing.language = payload.language
            existing.topic = payload.topic
            existing.preferred_time = payload.preferred_time or existing.preferred_time
            existing.message = payload.message or existing.message
            existing.enquiry_count += 1
            if existing.status == "closed":
                existing.status = "new"
            existing.follow_up_due_at = utcnow() + timedelta(hours=settings.follow_up_hours)
            db.commit()
            db.refresh(existing)
            return LeadCreateResponse(lead=existing, created=False)

        lead = Lead(
            name=payload.name,
            contact=payload.contact,
            contact_normalized=normalized,
            language=payload.language,
            topic=payload.topic,
            preferred_time=payload.preferred_time,
            message=payload.message,
            follow_up_due_at=utcnow() + timedelta(hours=settings.follow_up_hours),
        )
        db.add(lead)
        db.commit()
        db.refresh(lead)
        return LeadCreateResponse(lead=lead, created=True)

    @app.get("/leads", response_model=list[LeadOut])
    def list_leads(
        status: str | None = Query(default=None, pattern="^(new|contacted|booked|closed)$"),
        db: Session = Depends(get_db),
    ):
        stmt = select(Lead).order_by(Lead.created_at.desc())
        if status:
            stmt = stmt.where(Lead.status == status)
        return db.scalars(stmt).all()

    @app.get("/leads/overdue", response_model=list[LeadOut])
    def overdue_leads(db: Session = Depends(get_db)):
        """Leads still waiting past their follow-up deadline."""
        now = datetime.now(timezone.utc)
        stmt = (
            select(Lead)
            .where(Lead.status.in_(["new", "contacted"]), Lead.follow_up_due_at < now)
            .order_by(Lead.follow_up_due_at.asc())
        )
        return db.scalars(stmt).all()

    @app.patch("/leads/{lead_id}", response_model=LeadOut)
    def update_lead_status(
        lead_id: int, payload: LeadStatusUpdate, db: Session = Depends(get_db)
    ):
        lead = db.get(Lead, lead_id)
        if lead is None:
            raise HTTPException(status_code=404, detail="Lead not found")
        lead.status = payload.status
        db.commit()
        db.refresh(lead)
        return lead

    # --------------------------------------------------------- handoffs
    @app.get("/handoffs", response_model=HandoffQueue)
    def handoff_queue(db: Session = Depends(get_db)):
        """Everything waiting for a human: open escalations + new leads."""
        escalations = db.scalars(
            select(Escalation)
            .where(Escalation.status == "open")
            .order_by(Escalation.created_at.asc())
        ).all()
        new_leads = db.scalars(
            select(Lead).where(Lead.status == "new").order_by(Lead.created_at.asc())
        ).all()
        return HandoffQueue(escalations=escalations, new_leads=new_leads)

    @app.patch("/handoffs/{escalation_id}/resolve", response_model=EscalationOut)
    def resolve_escalation(escalation_id: int, db: Session = Depends(get_db)):
        escalation = db.get(Escalation, escalation_id)
        if escalation is None:
            raise HTTPException(status_code=404, detail="Escalation not found")
        escalation.status = "resolved"
        escalation.resolved_at = utcnow()
        db.commit()
        db.refresh(escalation)
        return escalation

    return app


app = create_app()
