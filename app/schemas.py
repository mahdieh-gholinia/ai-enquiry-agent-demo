"""Request/response schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)
    name: str | None = None
    contact: str | None = None
    language: str | None = Field(default=None, pattern="^(en|fa)$")


class ChatResponse(BaseModel):
    answer: str
    answered: bool
    escalated: bool
    escalation_id: int | None = None
    reason: str | None = None
    confidence: float
    language: str
    matched_topic: str | None = None
    matched_entry_id: str | None = None


class LeadCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    contact: str = Field(min_length=3, max_length=200)
    language: str = Field(default="en", pattern="^(en|fa)$")
    topic: str = Field(default="general", max_length=120)
    preferred_time: str | None = Field(default=None, max_length=200)
    message: str | None = Field(default=None, max_length=2000)


class LeadOut(BaseModel):
    id: int
    name: str
    contact: str
    language: str
    topic: str
    preferred_time: str | None
    message: str | None
    status: str
    enquiry_count: int
    follow_up_due_at: datetime
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class LeadCreateResponse(BaseModel):
    lead: LeadOut
    created: bool  # False when deduplicated into an existing lead


class LeadStatusUpdate(BaseModel):
    status: str = Field(pattern="^(new|contacted|booked|closed)$")


class EscalationOut(BaseModel):
    id: int
    question: str
    reason: str
    language: str
    name: str | None
    contact: str | None
    matched_topic: str | None
    confidence: float
    status: str
    created_at: datetime

    model_config = {"from_attributes": True}


class HandoffQueue(BaseModel):
    escalations: list[EscalationOut]
    new_leads: list[LeadOut]
