"""Settings from environment variables. No secrets required to run."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./agent_demo.db")
    # Minimum retrieval confidence to answer; below this, escalate.
    confidence_threshold: float = float(os.getenv("CONFIDENCE_THRESHOLD", "0.45"))
    # Hours after capture before an untouched lead counts as overdue.
    follow_up_hours: int = int(os.getenv("FOLLOW_UP_HOURS", "24"))

    # Optional LLM plug-in (off by default; demo never calls out).
    # In a client pilot an LLM may *rephrase* the approved answer or
    # classify intent, but it must never replace the approved content.
    llm_provider: str = os.getenv("LLM_PROVIDER", "none")  # none|openai-compatible
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_model: str = os.getenv("LLM_MODEL", "")
    llm_base_url: str = os.getenv("LLM_BASE_URL", "https://api.openai.com/v1")


settings = Settings()
