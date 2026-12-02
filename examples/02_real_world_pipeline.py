"""Real-world documentation CI gate example."""

from __future__ import annotations

from ste_writer import STELinter


def main() -> None:
    docs = {
        "runbook.md": (
            "---\ntitle: Restart Runbook\n---\n"
            "# Steps\n"
            "1. Drain active connections.\n"
            "2. Restart the worker process.\n"
            "3. Verify health check status.\n"
        ),
        "draft_spec.md": (
            "This is a pivotal testament to our holistic synergy; "
            "the pipeline was configured by the team."
        ),
    }
    linter = STELinter(max_words=20)
    for name, content in docs.items():
        rep = linter.audit(content)
        verdict = "PASS" if rep.ste_compliance_score >= 80.0 else "REWRITE"
        print(f"[{verdict}] {name}: score={rep.ste_compliance_score}%")


if __name__ == "__main__":
    main()
