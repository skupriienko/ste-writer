"""Mutation-readiness tests targeting boundary and scoring invariants."""

from __future__ import annotations

from ste_writer.lint import STELinter


def test_exact_max_words_boundary() -> None:
    exact = " ".join(["word"] * 25) + "."
    over = " ".join(["word"] * 26) + "."
    linter = STELinter(max_words=25)
    assert linter.audit(exact).oversized_sentences_count == 0
    assert linter.audit(over).oversized_sentences_count == 1


def test_score_bounds_and_semicolon_penalty() -> None:
    linter = STELinter(max_words=25)
    clean = linter.audit("Run the test. Verify the result.")
    semi = linter.audit("Run the test; verify the result.")
    assert clean.ste_compliance_score == 100.0
    assert semi.ste_compliance_score < clean.ste_compliance_score
    assert 0.0 <= semi.ste_compliance_score <= 100.0
