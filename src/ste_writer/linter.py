"""ste_writer — ASD-STE100 Issue 9 & Anti-AI Fluff Linter."""

from __future__ import annotations

import re
from typing import Any

PASSIVE_REGEX = re.compile(
    r"\b(is|are|was|were|be|been|being)\s+([a-z]+ed|[a-z]+en)\b", re.IGNORECASE
)

# Words ending in -ed/-en that are not past participles (false-positive filter)
NON_PARTICIPLES = {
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


def split_sentences(text: str) -> list[str]:
    clean_lines = []
    in_code = False
    for line in text.splitlines():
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


def audit_text(text: str, max_words: int = 25) -> dict[str, Any]:
    sentences = split_sentences(text)
    oversized = []
    passives = []
    ai_fluff = []

    for idx, s in enumerate(sentences, 1):
        words = s.split()
        if len(words) > max_words:
            oversized.append({"sentence_index": idx, "words": len(words), "text": s[:80] + "..."})

        # Check passive voice with false-positive filtering
        match = PASSIVE_REGEX.search(s)
        if match:
            candidate_participle = match.group(2).lower()
            if candidate_participle not in NON_PARTICIPLES:
                passives.append({"sentence_index": idx, "text": s[:80] + "..."})

        fluff_match = AI_FLUFF_REGEX.findall(s)
        if fluff_match:
            ai_fluff.append(
                {"sentence_index": idx, "markers": sorted(set(fluff_match)), "text": s[:80] + "..."}
            )

    total = len(sentences)
    score = 100.0
    if total > 0:
        penalty = (len(oversized) * 3 + len(passives) * 2 + len(ai_fluff) * 4) / total * 20
        score = max(0.0, min(100.0, 100.0 - penalty))

    return {
        "total_sentences": total,
        "oversized_sentences_count": len(oversized),
        "passive_voice_count": len(passives),
        "ai_fluff_count": len(ai_fluff),
        "ste_compliance_score": round(score, 1),
        "oversized": oversized,
        "passives": passives,
        "ai_fluff": ai_fluff,
    }
