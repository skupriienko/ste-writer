# ste-writer

**`ste-writer`** is a deterministic, zero-runtime-dependency Python 3.10+ package with reader-first documentation, strict verification contracts, and Pure Safe Rust (`#![forbid(unsafe_code)]`) acceleration where applicable.

## The Problem

Technical specs and agent prompts fail when buried in passive voice, semicolons, 40-word sentences, and generic AI buzzwords. `ste-writer` enforces aerospace ASD-STE100 Issue 9 clarity rules and flags 20 AI fluff markers using a linear-time pure-safe-Rust core with a 1:1 Python fallback.

[![Version: 1.1.1](https://img.shields.io/badge/version-1.1.1-blue.svg)](CHANGELOG.md)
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

Runnable examples:

```bash
python examples/01_quickstart.py
python examples/02_real_world_pipeline.py
python examples/03_edge_cases_and_benchmark.py
```

---

## Rules Enforced

- **Sentence Word Limit (ASD-STE100 Rule 4.2):** Flags sentences exceeding `--max-words` (default `25`).
- **Active Voice (ASD-STE100 Rule 1.4):** Flags passive constructions while filtering non-participle false positives (`open`, `even`, `wooden`).
- **No Semicolons (ASD-STE100):** Flags `;` and recommends splitting into full-stop sentences.
- **Anti-AI Fluff Scrubber:** Flags 20 machine-generated buzzword markers (`AI_FLUFF_MARKERS` in `ste_writer.lint`).
- **Markdown-Aware:** Strips YAML frontmatter and fenced code blocks before counting.

---

## Technical Architecture & Specialist Reference

- **Dual-Engine Kernel:** `STELinter.audit()` delegates to `ste-writer-rs --worker` (compiled with `#![forbid(unsafe_code)]`) over a 4-byte big-endian length-prefixed UTF-8 stdin/stdout pipe, with a 1:1 pure-Python fallback (`STE_WRITER_DISABLE_RUST=1`).
- **Single-Pass $O(N)$ Normalization:** Strips YAML frontmatter (`--- ... ---`), fenced code blocks, headings, and list prefixes in one linear pass before sentence segmentation.
- **Specification & Guides:** See [docs/spec.md](docs/spec.md), [docs/ARCHITECTURE_AND_RATIONALE.md](docs/ARCHITECTURE_AND_RATIONALE.md), and [docs/USAGE_AND_EXAMPLES.md](docs/USAGE_AND_EXAMPLES.md).

---

## When NOT to Use

- **Creative or literary prose:** ASD-STE100 targets technical procedures, specs, and prompts, not fiction or marketing copy.
- **Grammar-level syntax checking:** It audits sentence length, passive voice, semicolons, and fluff markers, not full English grammar.

## Competitive Comparison Matrix

| Capability | `ste-writer` | `Vale` (`vale-cli/vale`) | `textlint` | `proselint` | `HyperSTE` / `Acrolinx` |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Runtime dependencies | `0` (pure stdlib) | Go binary + style YAML | Node.js + plugins | Python | Enterprise license / plugin |
| ASD-STE100 Issue 9 core rules | Built-in (`25`-word, active, `;`) | Custom YAML rules | Custom JS rules | Partial style advice | Full official dictionary |
| AI fluff buzzword scrubber | Built-in (`20` markers) | Custom regex YAML | Custom rule | None | Enterprise AI modules |
| Markdown code/frontmatter stripping | Single-pass $O(N)$ | Native AST | AST via plugins | Basic | Authoring editor plugins |
| Safe Rust worker + fallback | `#![forbid(unsafe_code)]` | N/A (Go) | N/A (JS) | N/A (Python) | Proprietary |

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the dual-plane pipeline and [docs/COMPETITIVE_RESEARCH.md](docs/COMPETITIVE_RESEARCH.md) for the comparison matrix against `Vale`, `textlint`, `proselint`, `write-good`, `HyperSTE`, `Acrolinx`, and `Congree`.

---

## Testing & Verification

```bash
cargo test --manifest-path rust/Cargo.toml
pytest -q -W error
```

---

## Maintainer

Serhii Kupriienko (@skupriienko) — https://github.com/skupriienko · https://skupriienko.github.io/

## License

Distributed under the [MIT License](LICENSE).
