"""Atheris-backed fuzz harness and 300+ adversarial byte inputs for ste-writer."""

from __future__ import annotations

import os
import sys

import pytest

from ste_writer.rust_core import (

atheris = pytest.importorskip("atheris")
    audit_text_fallback,
    audit_text_via_rust,
    is_rust_available,
)


def _fuzz_one(data: bytes) -> None:
    fdp = atheris.FuzzedDataProvider(data)
    text = fdp.ConsumeUnicodeNoSurrogates(256)
    fb = audit_text_fallback(text, max_words=25)
    assert 0.0 <= fb["ste_compliance_score"] <= 100.0
    if is_rust_available():
        rs = audit_text_via_rust(text, max_words=25)
        assert 0.0 <= rs["ste_compliance_score"] <= 100.0


def _generate_adversarial_corpus() -> list[bytes]:
    seeds = [
        b"",
        b"---",
        b"---\ntitle: x\n",
        b"```python\ncode;\n```",
        b"Start; stop.",
        b"The system was deployed seamlessly.",
        b"\x00\xff\xfe\xfd",
    ]
    corpus: list[bytes] = list(seeds)
    for i in range(300):
        payload = bytes([(i * 41 + j * 17) % 256 for j in range((i % 64) + 1)])
        corpus.append(payload)
    return corpus


def test_adversarial_byte_corpus() -> None:
    corpus = _generate_adversarial_corpus()
    assert len(corpus) >= 300
    for sample in corpus:
        _fuzz_one(sample)


@pytest.mark.fuzz_long
def test_atheris_long_fuzz() -> None:
    if os.environ.get("RUN_ATHERIS_LONG") != "1":
        pytest.skip("Set RUN_ATHERIS_LONG=1 to run continuous Atheris fuzzing")
    atheris.Setup(sys.argv[:1], _fuzz_one)
    atheris.Fuzz()
