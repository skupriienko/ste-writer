"""Property-based tests and stateful verification for ste-writer."""

from __future__ import annotations

from hypothesis import given, settings
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, rule

from ste_writer.lint import STELinter
from ste_writer.rust_core import (
    audit_text_fallback,
    audit_text_via_rust,
    is_rust_available,
)


@given(
    text=st.text(
        alphabet=st.characters(whitelist_categories=("L", "N", "P", "Z"), max_codepoint=127),
        max_size=300,
    )
)
@settings(max_examples=50)
def test_rust_and_python_audit_parity(text: str) -> None:
    fb = audit_text_fallback(text, max_words=25)
    assert 0.0 <= fb["ste_compliance_score"] <= 100.0
    if is_rust_available():
        rs = audit_text_via_rust(text, max_words=25)
        assert rs["total_sentences"] == fb["total_sentences"]
        assert rs["oversized_sentences_count"] == fb["oversized_sentences_count"]
        assert rs["passive_voice_count"] == fb["passive_voice_count"]
        assert rs["ai_fluff_count"] == fb["ai_fluff_count"]
        assert rs["semicolon_count"] == fb["semicolon_count"]
        assert rs["ste_compliance_score"] == fb["ste_compliance_score"]


class LinterScoreStateMachine(RuleBasedStateMachine):
    """Stateful model verifying violation counts never decrease as bad sentences are appended."""

    def __init__(self) -> None:
        super().__init__()
        self.linter = STELinter(max_words=25)
        self.sentences: list[str] = ["Run the tool."]
        self.expected_semicolons = 0

    @rule()
    def append_clean_sentence(self) -> None:
        self.sentences.append("Check the output.")
        rep = self.linter.audit(" ".join(self.sentences))
        assert rep.semicolon_count == self.expected_semicolons

    @rule()
    def append_semicolon_sentence(self) -> None:
        self.sentences.append("Open the valve; check the gauge.")
        self.expected_semicolons += 1
        rep = self.linter.audit(" ".join(self.sentences))
        assert rep.semicolon_count == self.expected_semicolons


TestLinterStateful = LinterScoreStateMachine.TestCase
