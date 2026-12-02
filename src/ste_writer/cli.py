"""CLI interface for ste-writer."""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Sequence
from pathlib import Path

from ste_writer.lint import audit_text


def main(argv: Sequence[str] | None = None) -> None:
    raw_args = list(sys.argv[1:] if argv is None else argv)
    if raw_args and raw_args[0] == "audit":
        raw_args = raw_args[1:]

    parser = argparse.ArgumentParser(
        description="ste-writer: ASD-STE100 Issue 9 & Anti-AI Fluff Linter"
    )
    parser.add_argument("file", help="File to lint (Markdown, Spec, Prompt)")
    parser.add_argument(
        "--max-words", type=int, default=25, help="Max words per sentence (STE-100 default: 25)"
    )
    parser.add_argument("--json", action="store_true", help="Output raw JSON")

    args = parser.parse_args(raw_args)
    path = Path(args.file)
    if not path.exists():
        print(f"Error: File {args.file} not found.", file=sys.stderr)
        sys.exit(1)

    text = path.read_text(encoding="utf-8", errors="ignore")
    res = audit_text(text, max_words=args.max_words)

    if args.json:
        print(json.dumps(res, indent=2))
        return

    print(f"\nASD-STE100 & Anti-AI Audit for '{args.file}':")
    print(f"  - Total Sentences: {res['total_sentences']}")
    print(f"  - STE Compliance Score: {res['ste_compliance_score']}%")
    print(f"  - Oversized Sentences (> {args.max_words} words): {res['oversized_sentences_count']}")
    print(f"  - Passive Voice Instances: {res['passive_voice_count']}")
    print(f"  - AI Fluff Markers Found: {res['ai_fluff_count']}")
    print(f"  - Semicolons Found: {res['semicolon_count']}")

    if res["ai_fluff"]:
        print("\nAI-isms Detected:")
        for f in res["ai_fluff"][:10]:
            print(f"    - [{', '.join(f['markers'])}] {f['text']}")

    status = "OK" if res["ste_compliance_score"] >= 80.0 else "WARNING"
    print(
        f"\n[RECEIPT] status={status} sensor=ste_writer "
        f"score={res['ste_compliance_score']}% fluff={res['ai_fluff_count']}"
    )


if __name__ == "__main__":
    main()
