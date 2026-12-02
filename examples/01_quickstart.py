"""Quickstart example: audit clean and noisy technical specs."""

from __future__ import annotations

from ste_writer import STELinter, audit_text


def main() -> None:
    clean = "Install the package. Run the test suite. Check the exit code."
    noisy = "This robust tapestry was deployed seamlessly; we delve into the landscape."

    print("Clean:", audit_text(clean))
    report = STELinter(max_words=25).audit(noisy)
    print(
        f"Noisy: score={report.ste_compliance_score}, "
        f"passives={report.passive_voice_count}, "
        f"fluff={report.ai_fluff_count}, "
        f"semicolons={report.semicolon_count}"
    )


if __name__ == "__main__":
    main()
