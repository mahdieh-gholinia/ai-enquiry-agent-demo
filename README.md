# AI Enquiry Agent Demo

A small, safe enquiry agent for service businesses that get the same
questions after hours: schools, clinics, immigration consultants,
restaurants, shops, agencies. It answers **only** from content the
business owner approved, captures leads, and hands everything else to
a human — instead of guessing.

Built with **FastAPI + SQLAlchemy (SQLite)**. Runs fully offline: no
API keys, no external calls. The sample business is a fictional online
Persian language school with English/Persian FAQs.

## What it does

- **Grounded FAQ answering** — TF-IDF keyword retrieval over an
  approved knowledge base (`app/knowledge.py`). The reply is the
  approved entry's text, verbatim, with a confidence score and the
  matched topic returned for audit.
- **Refuses to guess** — below the confidence threshold, or on
  sensitive topics (medical, legal/immigration advice, payment-card
  details, emergencies), it says so politely in the visitor's language
  and creates a human handoff instead of inventing an answer. It will
  quote an approved price list, but never invent a discount.
- **Lead capture with deduplication** — name, contact, language,
  topic, preferred time. The same email/phone enquiring twice updates
  one lead and re-arms its follow-up deadline.
- **Human handoff queue** — open escalations + new leads in one
  endpoint, plus an overdue follow-up list so no enquiry is forgotten.
- **Audit log** — every exchange is stored with its matched entry and
  confidence, so the owner can review exactly what was answered.

## Architecture

```
app/
  knowledge.py   Approved FAQ entries (EN + FA) — the only answer source
  retrieval.py   Offline TF-IDF scoring, EN/FA tokenising, language detect
  agent.py       Safety rules: sensitive-topic refusal, threshold, escalation
  models.py      Lead / Escalation / ChatLog (SQLAlchemy)
  schemas.py     Pydantic request/response models
  config.py      Env settings; optional LLM plug-in (off by default)
  main.py        FastAPI app factory and routes
tests/
  test_agent.py  Grounding, escalation, dedup, handoff, overdue tests
```

An LLM provider can be plugged in later (`LLM_PROVIDER`, `LLM_API_KEY`,
`LLM_MODEL`, `LLM_BASE_URL`) to *rephrase* approved answers or classify
intent. It is disabled in this demo and must never replace the approved
content as the source of truth.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --reload
# API docs: http://127.0.0.1:8000/docs
```

Or with Docker:

```bash
docker compose up --build
```

## Try it (2-minute demo)

```bash
# 1) Known question -> answered from approved content
curl -s -X POST http://127.0.0.1:8000/chat \
  -H 'Content-Type: application/json' \
  -d '{"message": "Do you offer a free trial class?"}'

# 2) Persian question -> Persian approved answer
curl -s -X POST http://127.0.0.1:8000/chat \
  -H 'Content-Type: application/json' \
  -d '{"message": "شهریه کلاس‌ها چقدر است؟"}'

# 3) Unknown question -> refuses to guess, escalates to a human
curl -s -X POST http://127.0.0.1:8000/chat \
  -H 'Content-Type: application/json' \
  -d '{"message": "Can you give me a 50% discount?", "name": "Sara", "contact": "sara@example.com"}'

# 4) Capture the lead (send twice: second call deduplicates)
curl -s -X POST http://127.0.0.1:8000/leads \
  -H 'Content-Type: application/json' \
  -d '{"name": "Sara Ahmadi", "contact": "sara@example.com", "language": "fa", "topic": "trial_class", "preferred_time": "Weekday evenings Toronto time"}'

# 5) Everything waiting for a human, and what is overdue
curl -s http://127.0.0.1:8000/handoffs
curl -s http://127.0.0.1:8000/leads/overdue
```

## API summary

| Method | Path | Purpose |
|---|---|---|
| GET | `/health` | Status + knowledge-base size |
| GET | `/knowledge` | Approved topics the agent may answer |
| POST | `/chat` | Ask a question; answer or escalation |
| POST | `/leads` | Capture/update a lead (deduplicated by contact) |
| GET | `/leads?status=new` | List leads, optional status filter |
| GET | `/leads/overdue` | Leads past their follow-up deadline |
| PATCH | `/leads/{id}` | Update lead status |
| GET | `/handoffs` | Open escalations + new leads for the team |
| PATCH | `/handoffs/{id}/resolve` | Mark an escalation handled |

## Safety rules

- **Approved content only.** No entry, no answer. Prices and policies
  are quoted only if the owner put them in the knowledge base.
- **Human handoff, always available.** Low confidence and sensitive
  topics go to a person; the agent never gives medical or legal
  advice and never collects payment-card details in chat.
- **Minimal personal data.** Lead capture stores contact details for
  follow-up only; pilots start with sample data, and real customer
  data stays in the client's own accounts with least-privilege access.
- **Auditable.** Every answer logs its source entry and confidence.

## Tests

```bash
pytest
```

Covers: known FAQ answered from the KB, Persian Q&A, approved price
quoted but discount refused, unknown question escalated, sensitive
topic refused, lead capture + email/phone deduplication, handoff
queue, and the overdue follow-up list.

## From demo to client pilot

A typical pilot is **5–8 business days** (example range
**CAD 950–1,600** fixed, depending on scope): replace the sample
knowledge base with the client's approved FAQ/prices/policies, embed
the chat on their website (WhatsApp via the official API is a second
step), connect lead capture to their CRM or email, tune the confidence
threshold on a test set of real questions, and hand over with the
audit log and an owner review session. Contract, prepayment, and a
lawful payment route are agreed before work starts; the client pays
any third-party API/message costs directly.
