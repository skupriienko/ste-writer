"""Edge-case handling and Rust vs pure-Python fallback throughput benchmark."""

from __future__ import annotations

import time

from ste_writer.rust_core import (
    audit_text_fallback,
    audit_text_via_rust,
    is_rust_available,
)


def main() -> None:
    sample = " ".join(
        [
            "The server was restarted; this is a robust tapestry."
            if i % 2 == 0
            else "Run the test suite now."
            for i in range(1000)
        ]
    )

    t0 = time.perf_counter()
    fb = audit_text_fallback(sample, max_words=25)
    py_ms = (time.perf_counter() - t0) * 1000.0
    print(
        f"Python fallback: 1,000 sentences in {py_ms:.2f} ms (score={fb['ste_compliance_score']})"
    )

    if is_rust_available():
        t1 = time.perf_counter()
        rs = audit_text_via_rust(sample, max_words=25)
        rs_ms = (time.perf_counter() - t1) * 1000.0
        print(
            f"Rust worker    : 1,000 sentences in {rs_ms:.2f} ms (score={rs['ste_compliance_score']})"
        )
    else:
        print("Rust worker    : binary not built; using Python fallback")


if __name__ == "__main__":
    main()
