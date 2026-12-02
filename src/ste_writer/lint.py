"""ste_writer — ASD-STE100 Issue 9 & Anti-AI Fluff Linter."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from ste_writer.rust_core import audit_text_kernel, split_sentences_fallback
from ste_writer.rust_core.fallback import (
    AI_FLUFF_MARKERS,
    AI_FLUFF_REGEX,
    NON_PARTICIPLES,
    PASSIVE_REGEX,
)

__all__ = [
    "AI_FLUFF_MARKERS",
    "AI_FLUFF_REGEX",
    "NON_PARTICIPLES",
    "PASSIVE_REGEX",
    "AuditReport",
    "STELinter",
    "audit_text",
    "split_sentences",
]


@dataclass(frozen=True)
class AuditReport:
    """Outcome of ASD-STE100 and anti-fluff analysis."""

    total_sentences: int
    oversized_sentences_count: int
    passive_voice_count: int
    ai_fluff_count: int
    ste_compliance_score: float
    semicolon_count: int = 0
    oversized: list[dict[str, Any]] = field(default_factory=list)
    passives: list[dict[str, Any]] = field(default_factory=list)
    ai_fluff: list[dict[str, Any]] = field(default_factory=list)
    semicolons: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_sentences": self.total_sentences,
            "oversized_sentences_count": self.oversized_sentences_count,
            "passive_voice_count": self.passive_voice_count,
            "ai_fluff_count": self.ai_fluff_count,
            "semicolon_count": self.semicolon_count,
            "ste_compliance_score": self.ste_compliance_score,
            "oversized": self.oversized,
            "passives": self.passives,
            "ai_fluff": self.ai_fluff,
            "semicolons": self.semicolons,
        }


class STELinter:
    """Evaluates text against aerospace ASD-STE100 and AI fluff patterns."""

    def __init__(self, max_words: int = 25) -> None:
        self.max_words = max_words

    @staticmethod
    def split_sentences(text: str) -> list[str]:
        """Strip frontmatter and code blocks, then segment text into sentences."""
        return split_sentences_fallback(text)

    def audit(self, text: str) -> AuditReport:
        """Audit text and produce a structured AuditReport."""
        res = audit_text_kernel(text, max_words=self.max_words)
        return AuditReport(
            total_sentences=int(res["total_sentences"]),
            oversized_sentences_count=int(res["oversized_sentences_count"]),
            passive_voice_count=int(res["passive_voice_count"]),
            ai_fluff_count=int(res["ai_fluff_count"]),
            semicolon_count=int(res.get("semicolon_count", 0)),
            ste_compliance_score=float(res["ste_compliance_score"]),
            oversized=list(res["oversized"]),
            passives=list(res["passives"]),
            ai_fluff=list(res["ai_fluff"]),
            semicolons=list(res.get("semicolons", [])),
        )


_DEFAULT_LINTER = STELinter()


def split_sentences(text: str) -> list[str]:
    return STELinter.split_sentences(text)


def audit_text(text: str, max_words: int = 25) -> dict[str, Any]:
    linter = _DEFAULT_LINTER if max_words == 25 else STELinter(max_words=max_words)
    return linter.audit(text).to_dict()
