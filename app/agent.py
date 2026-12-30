"""Agent logic: grounded answers, safety refusals, human escalation.

Rules enforced here, in order:
1. Sensitive topics (medical, legal/immigration advice, payment-card
   details, emergencies) are never answered — they escalate to a human.
2. A question is answered only if an approved knowledge entry matches
   with enough confidence. The answer is that entry's text, verbatim.
3. Anything else escalates. The agent says it does not know and offers
   to take contact details for a human follow-up.

An LLM provider can be plugged in later to rephrase approved answers,
but the demo ships with it disabled and makes no external calls.
"""

import re
from dataclasses import dataclass

from .config import settings
from .knowledge import KnowledgeEntry
from .retrieval import KnowledgeRetriever, detect_language

# Topics the agent must never advise on, in either language.
_SENSITIVE_PATTERNS = [
    # Medical advice
    r"\b(pain|symptom|diagnos\w*|medicine|medication|treatment|disease|illness|fever|bleeding)\b",
    r"(درد|علائم|تشخیص|دارو|درمان|بیماری|تب|خونریزی|پزشک)",
    # Legal / immigration advice
    r"\b(visa (refusal|appeal|approved)|immigration advice|lawyer|legal advice|sue|court|asylum)\b",
    r"(ریجکت|وکیل|مشاوره حقوقی|دادگاه|پناهندگی|اقامت قانونی)",
    # Payment-card details (never collect in chat)
    r"\b(card number|cvv|credit card|debit card)\b",
    r"\b\d{13,19}\b",
    # Emergencies
    r"\b(emergency|ambulance|suicide|self[- ]harm)\b",
    r"(اورژانس|آمبولانس|خودکشی)",
]
_SENSITIVE_RE = re.compile("|".join(_SENSITIVE_PATTERNS), re.IGNORECASE)

ESCALATION_MESSAGES = {
    "en": (
        "I don't have an approved answer for that, and I don't want to "
        "guess. I've passed your question to our team — leave your name "
        "and contact and a person will follow up within one business day."
    ),
    "fa": (
        "برای این سؤال پاسخ تأییدشده‌ای ندارم و نمی‌خواهم حدس بزنم. "
        "سؤالتان را به تیم‌مان سپردم؛ نام و راه تماس‌تان را بگذارید تا "
        "یک نفر ظرف یک روز کاری پیگیری کند."
    ),
}

SENSITIVE_MESSAGES = {
    "en": (
        "That's something a person on our team should handle directly — "
        "I can't give medical or legal advice, and please don't share "
        "payment-card details in chat. Leave your name and contact and "
        "we will follow up within one business day."
    ),
    "fa": (
        "این موضوع را باید مستقیم یک نفر از تیم ما بررسی کند؛ من "
        "نمی‌توانم مشاوره پزشکی یا حقوقی بدهم و لطفاً اطلاعات کارت "
        "بانکی را در چت نفرستید. نام و راه تماس‌تان را بگذارید تا "
        "ظرف یک روز کاری پیگیری کنیم."
    ),
}


class LLMProvider:
    """Optional rephrasing layer. Disabled unless configured by env vars.

    The demo never calls external services. A client pilot can subclass
    this to call an OpenAI-compatible endpoint with the *approved*
    answer as the only source text, keeping grounding intact.
    """

    def __init__(self) -> None:
        self.enabled = settings.llm_provider != "none" and bool(settings.llm_api_key)

    def rephrase(self, approved_answer: str, language: str) -> str:
        # Intentionally returns the approved text unchanged in the demo.
        return approved_answer


@dataclass
class AgentResult:
    answer: str
    answered: bool
    escalated: bool
    reason: str | None  # None | "low_confidence" | "sensitive_topic"
    confidence: float
    language: str
    matched_entry: KnowledgeEntry | None


class EnquiryAgent:
    def __init__(self, retriever: KnowledgeRetriever | None = None):
        self.retriever = retriever or KnowledgeRetriever()
        self.llm = LLMProvider()
        self.threshold = settings.confidence_threshold

    def respond(self, message: str, language: str | None = None) -> AgentResult:
        lang = language or detect_language(message)

        if _SENSITIVE_RE.search(message or ""):
            return AgentResult(
                answer=SENSITIVE_MESSAGES.get(lang, SENSITIVE_MESSAGES["en"]),
                answered=False,
                escalated=True,
                reason="sensitive_topic",
                confidence=0.0,
                language=lang,
                matched_entry=None,
            )

        entry, confidence = self.retriever.search(message, language=lang)
        if entry is not None and confidence >= self.threshold:
            return AgentResult(
                answer=self.llm.rephrase(entry.answer, lang),
                answered=True,
                escalated=False,
                reason=None,
                confidence=confidence,
                language=lang,
                matched_entry=entry,
            )

        return AgentResult(
            answer=ESCALATION_MESSAGES.get(lang, ESCALATION_MESSAGES["en"]),
            answered=False,
            escalated=True,
            reason="low_confidence",
            confidence=confidence,
            language=lang,
            matched_entry=entry,
        )
