# ste-writer

Technical specs and agent prompts fail when buried in passive voice, semicolons, 40-word sentences, and generic AI buzzwords. `ste-writer` enforces aerospace ASD-STE100 Issue 9 clarity rules and strips 20 AI fluff markers using a linear-time pure safe Rust core with a 1:1 Python fallback.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](pyproject.toml)

---

## Quickstart

```bash
cargo build --release --manifest-path rust/Cargo.toml
pip install -e ".[dev]"
ste-writer audit README.md --max-words 25 --json
ste-writer README.md --max-words 25
```

```python
from ste_writer import STELinter, audit_text

res = audit_text("The service was restarted; it is a robust tapestry.")
print(res["ste_compliance_score"], res["semicolon_count"], res["ai_fluff_count"])
```

---

## Rules Enforced

- **Sentence Word Limit (ASD-STE100 Rule 4.2):** Flags sentences exceeding `--max-words` (default `25`).
- **Active Voice (ASD-STE100 Rule 1.4):** Flags passive constructions while filtering non-participle false positives (`open`, `even`, `wooden`).
- **No Semicolons (ASD-STE100):** Flags `;` and recommends splitting into full-stop sentences.
- **Anti-AI Fluff Scrubber:** Catches 20 buzzwords (`delve`, `tapestry`, `testament`, `seamless`, `robust`, `holistic`, etc.).
- **Markdown-Aware:** Strips YAML frontmatter and fenced code blocks before counting.

---

## When NOT to Use

- **Creative or literary prose:** ASD-STE100 targets technical procedures, specs, and prompts, not fiction or marketing copy.
- **Grammar-level syntax checking:** It audits sentence length, passive voice, semicolons, and fluff markers, not full English grammar.

---

## Testing & Verification

```bash
cargo test --manifest-path rust/Cargo.toml
pytest -q -W error
```

See [docs/ARCHITECTURE_AND_RATIONALE.md](docs/ARCHITECTURE_AND_RATIONALE.md) and [docs/USAGE_AND_EXAMPLES.md](docs/USAGE_AND_EXAMPLES.md) for details.

## License

Distributed under the [MIT License](LICENSE).
