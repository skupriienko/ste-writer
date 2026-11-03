"""ste_writer — ASD-STE100 Issue 9 & Anti-AI Fluff Linter."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

PASSIVE_REGEX = re.compile(
    r"\b(is|are|was|were|be|been|being)\s+([a-z]+ed|[a-z]+en)\b", re.IGNORECASE
)

# Words ending in -ed/-en that are not past participles (false-positive filter)
NON_PARTICIPLES = frozenset(
    {
        "speed",
        "need",
        "seed",
        "bleed",
        "feed",
        "weed",
        "breed",
        "steed",
        "even",
        "open",
        "often",
        "seven",
        "ten",
        "chicken",
        "kitchen",
        "sudden",
        "frozen",
        "wooden",
        "golden",
    }
)

AI_FLUFF_MARKERS = [
    r"\bdelve\b",
    r"\btestament\b",
    r"\btapestry\b",
    r"\bin conclusion\b",
    r"\bcrucial\b",
    r"\bbeacon\b",
    r"\bdive into\b",
    r"\bseamless\b",
    r"\belevate\b",
    r"\bgame-changer\b",
    r"\bmultifaceted\b",
    r"\brobust\b",
    r"\bpivotal\b",
    r"\bnavigating\b",
    r"\bfoster\b",
    r"\bholistic\b",
    r"\bsynergy\b",
    r"\bunlock\b",
    r"\blandscape\b",
    r"\brevolutionize\b",
]
AI_FLUFF_REGEX = re.compile("|".join(AI_FLUFF_MARKERS), re.IGNORECASE)


@dataclass(frozen=True)
class AuditReport:
    """Outcome of ASD-STE100 and anti-fluff analysis."""

    total_sentences: int
    oversized_sentences_count: int
    passive_voice_count: int
    ai_fluff_count: int
    ste_compliance_score: float
    oversized: list[dict[str, Any]] = field(default_factory=list)
    passives: list[dict[str, Any]] = field(default_factory=list)
    ai_fluff: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "total_sentences": self.total_sentences,
            "oversized_sentences_count": self.oversized_sentences_count,
            "passive_voice_count": self.passive_voice_count,
            "ai_fluff_count": self.ai_fluff_count,
            "ste_compliance_score": self.ste_compliance_score,
            "oversized": self.oversized,
            "passives": self.passives,
            "ai_fluff": self.ai_fluff,
        }


class STELinter:
    """Evaluates text against aerospace ASD-STE100 and AI fluff patterns."""

    def __init__(self, max_words: int = 25) -> None:
        self.max_words = max_words

    @staticmethod
    def split_sentences(text: str) -> list[str]:
        """Strips frontmatter and code blocks, then segments text into sentences."""
        stripped = re.sub(r"^---\s*\n.*?\n---\s*\n", "", text, flags=re.DOTALL)
        clean_lines = []
        in_code = False
        for line in stripped.splitlines():
            trimmed = line.strip()
            if trimmed.startswith("```"):
                in_code = not in_code
                continue
            if in_code or trimmed.startswith(("#", "---")):
                continue
            trimmed = re.sub(r"^(\*|-|\d+\.)\s+", "", trimmed)
            if trimmed:
                clean_lines.append(trimmed)

        content = " ".join(clean_lines)
        sentences = re.split(r"(?<=[.!?])\s+", content)
        return [s.strip() for s in sentences if s.strip()]

    def audit(self, text: str) -> AuditReport:
        """Audits text and produces structured AuditReport."""
        sentences = self.split_sentences(text)
        oversized: list[dict[str, Any]] = []
        passives: list[dict[str, Any]] = []
        ai_fluff: list[dict[str, Any]] = []

        for idx, s in enumerate(sentences, 1):
            words = s.split()
            if len(words) > self.max_words:
                oversized.append(
                    {
                        "sentence_index": idx,
                        "words": len(words),
                        "text": s[:80] + "...",
                    }
                )

            match = PASSIVE_REGEX.search(s)
            if match:
                participle = match.group(2).lower()
                if participle not in NON_PARTICIPLES:
                    passives.append(
                        {
                            "sentence_index": idx,
                            "text": s[:80] + "...",
                        }
                    )

            fluff_match = AI_FLUFF_REGEX.findall(s)
            if fluff_match:
                ai_fluff.append(
                    {
                        "sentence_index": idx,
                        "markers": sorted(set(fluff_match)),
                        "text": s[:80] + "...",
                    }
                )

        total = len(sentences)
        score = 100.0
        if total > 0:
            penalty = (len(oversized) * 3 + len(passives) * 2 + len(ai_fluff) * 4) / total * 20
            score = max(0.0, min(100.0, 100.0 - penalty))

        return AuditReport(
            total_sentences=total,
            oversized_sentences_count=len(oversized),
            passive_voice_count=len(passives),
            ai_fluff_count=len(ai_fluff),
            ste_compliance_score=round(score, 1),
            oversized=oversized,
            passives=passives,
            ai_fluff=ai_fluff,
        )


_DEFAULT_LINTER = STELinter()


def split_sentences(text: str) -> list[str]:
    return STELinter.split_sentences(text)


def audit_text(text: str, max_words: int = 25) -> dict[str, Any]:
    linter = _DEFAULT_LINTER if max_words == 25 else STELinter(max_words=max_words)
    return linter.audit(text).to_dict()
