"""Rust acceleration core with 1:1 pure-Python fallback for ste-writer."""

from ste_writer.rust_core.fallback import audit_text_fallback, split_sentences_fallback
from ste_writer.rust_core.worker import (
    audit_text_kernel,
    audit_text_via_rust,
    is_rust_available,
)

__all__ = [
    "audit_text_fallback",
    "audit_text_kernel",
    "audit_text_via_rust",
    "is_rust_available",
    "split_sentences_fallback",
]
