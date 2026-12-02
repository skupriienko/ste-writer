"""Unit tests for ste_writer core linting, semicolon rule, and Rust/fallback parity."""

from __future__ import annotations

from ste_writer.lint import AuditReport, STELinter, audit_text, split_sentences
from ste_writer.rust_core import (
    audit_text_fallback,
    audit_text_via_rust,
    is_rust_available,
)


def test_split_sentences_strips_frontmatter_and_code_blocks() -> None:
    doc = (
        "---\n"
        "title: Spec\n"
        "---\n"
        "# Heading\n"
        "```python\n"
        "x = 1; y = 2\n"
        "```\n"
        "1. Install the tool. Run the tests!\n"
    )
    sentences = split_sentences(doc)
    assert sentences == ["Install the tool.", "Run the tests!"]


def test_semicolon_detection_asd_ste100() -> None:
    """ASD-STE100 forbids semicolons and recommends full stops."""
    text = "Start the engine; check the pressure gauge."
    report = STELinter().audit(text)
    assert isinstance(report, AuditReport)
    assert report.semicolon_count == 1
    assert len(report.semicolons) == 1
    assert report.ste_compliance_score < 100.0


def test_non_participles_not_flagged_as_passive() -> None:
    text = "The door is open. The train is even."
    res = audit_text(text)
    assert res["passive_voice_count"] == 0


def test_oversized_and_fluff_detection() -> None:
    long_sentence = " ".join(["word"] * 30) + "."
    res = audit_text(f"{long_sentence} We delve into a seamless tapestry.")
    assert res["oversized_sentences_count"] == 1
    assert res["ai_fluff_count"] == 1


def test_rust_and_fallback_parity() -> None:
    text = (
        "---\nname: demo\n---\n"
        "The system was deployed; it is a robust tapestry.\n"
        "Run the verification script now.\n"
    )
    fb = audit_text_fallback(text, max_words=25)
    assert fb["semicolon_count"] == 1
    assert fb["passive_voice_count"] == 1
    assert fb["ai_fluff_count"] == 1
    if is_rust_available():
        rs = audit_text_via_rust(text, max_words=25)
        assert rs["total_sentences"] == fb["total_sentences"]
        assert rs["oversized_sentences_count"] == fb["oversized_sentences_count"]
        assert rs["passive_voice_count"] == fb["passive_voice_count"]
        assert rs["ai_fluff_count"] == fb["ai_fluff_count"]
        assert rs["semicolon_count"] == fb["semicolon_count"]
        assert rs["ste_compliance_score"] == fb["ste_compliance_score"]
