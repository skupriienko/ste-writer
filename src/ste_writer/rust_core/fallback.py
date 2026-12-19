"""Pure-Python 1:1 fallback for the ste-writer Rust core."""

from __future__ import annotations

import re
from typing import Any

PASSIVE_REGEX = re.compile(
    r"\b(is|are|was|were|be|been|being)\s+([a-z]+ed|[a-z]+en)\b", re.IGNORECASE
)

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


def split_sentences_fallback(text: str) -> list[str]:
    """Strip frontmatter and code blocks, then segment text into sentences."""
    stripped = re.sub(r"^---\s*\n.*?\n---\s*\n", "", text, flags=re.DOTALL)
    clean_lines: list[str] = []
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


def audit_text_fallback(text: str, max_words: int = 25) -> dict[str, Any]:
    """Run ASD-STE100 and anti-AI fluff audit in pure Python."""
    sentences = split_sentences_fallback(text)
    oversized: list[dict[str, Any]] = []
    passives: list[dict[str, Any]] = []
    ai_fluff: list[dict[str, Any]] = []
    semicolons: list[dict[str, Any]] = []

    for idx, s in enumerate(sentences, 1):
        words = s.split()
        if len(words) > max_words:
            oversized.append({"sentence_index": idx, "words": len(words), "text": s[:80] + "..."})

        match = PASSIVE_REGEX.search(s)
        if match:
            participle = match.group(2).lower()
            if participle not in NON_PARTICIPLES:
                passives.append({"sentence_index": idx, "text": s[:80] + "..."})

        fluff_match = AI_FLUFF_REGEX.findall(s)
        if fluff_match:
            ai_fluff.append(
                {
                    "sentence_index": idx,
                    "markers": sorted(set(fluff_match)),
                    "text": s[:80] + "...",
                }
            )

        if ";" in s:
            semicolons.append({"sentence_index": idx, "text": s[:80] + "..."})

    total = len(sentences)
    score = 100.0
    if total > 0:
        penalty = (
            (len(oversized) * 3 + len(passives) * 2 + len(ai_fluff) * 4 + len(semicolons) * 2)
            / total
            * 20
        )
        score = max(0.0, min(100.0, 100.0 - penalty))

    return {
        "total_sentences": total,
        "oversized_sentences_count": len(oversized),
        "passive_voice_count": len(passives),
        "ai_fluff_count": len(ai_fluff),
        "semicolon_count": len(semicolons),
        "ste_compliance_score": round(score, 1),
        "oversized": oversized,
        "passives": passives,
        "ai_fluff": ai_fluff,
        "semicolons": semicolons,
    }
