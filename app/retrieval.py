"""Offline keyword/TF-IDF retrieval over the approved knowledge base.

No external API keys and no network calls: the demo runs anywhere.
Scoring is deliberately simple and explainable — a business owner can
see exactly which approved entry matched and why. In a client pilot
this layer can be swapped for embeddings or an LLM re-ranker without
changing the safety rules in ``agent.py``.
"""

import math
import re
from collections import Counter

from .knowledge import KNOWLEDGE_BASE, KnowledgeEntry

_TOKEN_RE = re.compile(r"[a-z0-9]+|[\u0600-\u06FF]+")
_PERSIAN_RE = re.compile(r"[\u0600-\u06FF]")

_STOPWORDS = {
    # English
    "a", "an", "the", "is", "are", "do", "does", "you", "your", "i", "we",
    "to", "of", "for", "in", "on", "at", "and", "or", "can", "could",
    "please", "hi", "hello", "thanks", "thank", "me", "my", "it", "this",
    "that", "with", "have", "has", "what", "how", "when", "where",
    # Persian (common function words)
    "را", "و", "در", "به", "از", "که", "این", "آن", "برای", "با", "است",
    "هست", "می", "شود", "چه", "چطور", "سلام", "لطفا", "لطفاً", "من", "شما",
    "دارید", "دارم", "هستید", "می‌شود", "می‌خواهم", "میخواهم",
}


def detect_language(text: str) -> str:
    """Return "fa" if the text contains Persian script, else "en"."""
    return "fa" if _PERSIAN_RE.search(text or "") else "en"


def tokenize(text: str) -> list[str]:
    tokens = _TOKEN_RE.findall((text or "").lower())
    # Normalise Arabic-script variants common in Persian typing.
    normalised = [
        t.replace("ي", "ی").replace("ك", "ک").replace("ة", "ه") for t in tokens
    ]
    return [t for t in normalised if t not in _STOPWORDS and len(t) > 1]


class KnowledgeRetriever:
    """TF-IDF cosine-style scoring over question + keywords + answer."""

    def __init__(self, entries: tuple[KnowledgeEntry, ...] = KNOWLEDGE_BASE):
        self.entries = entries
        self._doc_tokens: list[Counter] = []
        doc_freq: Counter = Counter()
        for entry in entries:
            # Question and keywords count double: they describe intent,
            # the answer is supporting evidence.
            text = " ".join(
                [entry.question, entry.question, *entry.keywords, *entry.keywords, entry.answer]
            )
            counts = Counter(tokenize(text))
            self._doc_tokens.append(counts)
            doc_freq.update(counts.keys())
        n = len(entries)
        self._idf = {
            term: math.log((n + 1) / (df + 1)) + 1.0 for term, df in doc_freq.items()
        }

    def search(self, query: str, language: str | None = None) -> tuple[KnowledgeEntry | None, float]:
        """Return (best entry, confidence 0..1).

        Confidence combines TF-IDF score with query-token coverage, so a
        long unrelated question that happens to share one word stays low.
        Entries in the query's language get a small boost so an English
        question is answered with the English entry of the same topic.
        """
        lang = language or detect_language(query)
        query_tokens = tokenize(query)
        if not query_tokens:
            return None, 0.0
        query_counts = Counter(query_tokens)

        best_entry: KnowledgeEntry | None = None
        best_score = 0.0
        for entry, doc_counts in zip(self.entries, self._doc_tokens):
            score = 0.0
            matched = 0
            for term, q_count in query_counts.items():
                if term in doc_counts:
                    matched += 1
                    score += q_count * (1.0 + math.log(doc_counts[term])) * self._idf.get(term, 1.0)
            if matched == 0:
                continue
            coverage = matched / len(query_counts)
            # Normalise: full coverage with strong terms approaches 1.
            confidence = min(1.0, (score / (score + 4.0)) * (0.3 + 0.7 * coverage))
            if entry.language == lang:
                confidence = min(1.0, confidence * 1.15)
            else:
                confidence *= 0.85
            if confidence > best_score:
                best_score = confidence
                best_entry = entry
        return best_entry, round(best_score, 3)
