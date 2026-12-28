# `ste-writer` Architecture

## Overview

`ste-writer` is a linear-time, zero-dependency technical prose linter that enforces aerospace **ASD-STE100 Issue 9** clarity rules (sentence word limit, active voice, no semicolons) and flags 20 machine-generated buzzword markers (`AI_FLUFF_MARKERS` in `ste_writer.lint`). It is designed for CI/CD docs-as-code gates, engineering specifications, and LLM agent prompts where ambiguous, verbose prose causes downstream misinterpretation.

The Python package (`dependencies = []`, Python 3.10+) delegates hot-path auditing to an optional Pure Safe Rust (`#![forbid(unsafe_code)]`) worker (`ste-writer-rs --worker`) over a 4-byte big-endian length-prefixed UTF-8 stdin/stdout pipe, with a 1:1 pure-Python fallback (`STE_WRITER_DISABLE_RUST=1`).

## Dual-Plane System Architecture

```text
  Markdown / Plaintext Input (CLI audit | Python audit_text() / STELinter)
                                    |
                                    v
  +------------------------------------------------------------------------+
  |              Single-Pass O(N) Normalization Layer                      |
  |  Strip YAML frontmatter (--- ... ---), fenced code blocks,             |
  |  headings, and list prefixes in one linear pass                        |
  +---------------------------------+--------------------------------------+
                                    |
                                    v
  +------------------------------------------------------------------------+
  |                Dual-Engine Kernel (STELinter.audit())                  |
  |  [ste-writer-rs --worker: #![forbid(unsafe_code)] Rust]                |
  |  (4-byte big-endian length-prefixed UTF-8 stdin/stdout pipe)           |
  |                            OR                                          |
  |  [Pure-Python 1:1 fallback (STE_WRITER_DISABLE_RUST=1)]                |
  +---------------------------------+--------------------------------------+
                                    |
                                    v
  JSON / CLI Audit Report:
    ste_compliance_score | semicolon_count | ai_fluff_count | violations
```

## Module & Symbol Responsibilities

| Module / Component | Key Symbols | Responsibility |
| :--- | :--- | :--- |
| `ste_writer` | `STELinter`, `audit_text()` | Public Python API executing normalization, rule evaluation, and scoring with deterministic dict output. |
| `ste_writer.lint` | `AI_FLUFF_MARKERS` | Defines the 20 curated AI buzzword markers and core ASD-STE100 Issue 9 lint rules (`--max-words`, active voice, semicolons). |
| `ste_writer.cli` | `main()` (`audit`, `--max-words`, `--json`) | CLI entrypoint supporting both `ste-writer audit README.md --max-words 25 --json` and shorthand `ste-writer README.md --max-words 25`. |
| `rust/` worker | `ste-writer-rs` (`--worker`) | `#![forbid(unsafe_code)]` Rust binary implementing linear-time normalization and rule evaluation over 4-byte BE length-prefixed UTF-8 stdio IPC. |
| `src/ste_writer/rust_core/` | Fallback router & pipe client | Manages persistent worker lifecycle and routes transparently to pure-Python when `STE_WRITER_DISABLE_RUST=1` or binary is absent. |

## Rules Enforced (ASD-STE100 Issue 9 + Anti-Fluff)

| Rule | Source | Threshold / Behavior |
| :--- | :--- | :--- |
| **Sentence Word Limit** | ASD-STE100 Rule 4.2 | Flags sentences exceeding `--max-words` (default `25`). |
| **Active Voice** | ASD-STE100 Rule 1.4 | Flags passive constructions while filtering non-participle false positives (`open`, `even`, `wooden`). |
| **No Semicolons** | ASD-STE100 punctuation | Flags `;` and recommends splitting into full-stop sentences. |
| **Anti-AI Fluff Scrubber** | `AI_FLUFF_MARKERS` | Flags 20 generic LLM buzzword markers (`robust`, `tapestry`, etc.) in technical prose. |
| **Markdown Awareness** | Single-pass normalizer | Strips YAML frontmatter (`--- ... ---`), fenced code blocks, headings, and list prefixes before counting. |

## Framing Protocol (`ste-writer-rs --worker`)

Unlike naive newline-delimited JSON protocols that break on embedded newlines or require escaping overhead for large Markdown documents, `ste-writer` frames worker IPC messages using a **4-byte big-endian unsigned length prefix** followed by raw UTF-8 bytes:

```text
  [4-byte BE uint32 length][UTF-8 payload bytes ...]
```

This guarantees exact message boundaries, safe binary framing, and deterministic single-pass parsing on both Python and Rust sides.

## AIAG-VDA FMEA Table

| Failure Mode | Potential Effect | Severity | Cause | Occurrence | Detection | Mitigation |
| :--- | :--- | :---: | :--- | :---: | :--- | :--- |
| Code blocks counted as prose | Flood of false-positive violations | 7 | Unstripped fenced Markdown blocks | 3 | Markdown fixture tests | Single-pass $O(N)$ normalizer strips YAML frontmatter and fenced blocks first |
| Non-participle flagged as passive | Noisy false positives on adjectives | 6 | Naive `-en`/`-ed` suffix matching | 4 | Unit tests (`open`, `even`, `wooden`) | Explicit non-participle allowlist in active-voice rule |
| Truncated stdio IPC frame | Worker hang or JSON decode error | 7 | Partial pipe read or crash | 2 | Length-prefix frame reader | Validate 4-byte BE header; fallback cleanly to pure-Python |
| Rust worker binary unavailable | CLI failure on Python-only install | 4 | Installed without Cargo build | 4 | Worker probe in `rust_core` | Automatic 1:1 pure-Python fallback (`STE_WRITER_DISABLE_RUST=1`) |
| Over-strict linting on creative prose | Unwanted rewrites of marketing copy | 4 | Wrong tool selected for genre | 3 | Docs review | Documented explicitly in `When NOT to Use` |

## Operational Boundaries & Non-Goals

- **Not a Full Grammar Checker:** Audits sentence length, passive voice, semicolons, and fluff markers; does not perform full English syntax or spelling checks.
- **Not for Creative or Literary Prose:** ASD-STE100 optimizes technical specifications, procedures, and agent prompts—not fiction, essays, or brand marketing copy.
- **Not an Official ASD-STE100 Dictionary Suite:** Commercial tools (`HyperSTE`, `Acrolinx`, `Congree`) license the full official approved-word dictionary; `ste-writer` enforces structural clarity rules without proprietary dictionary lock-in.

## Verification Strategy

- `cargo test --manifest-path rust/Cargo.toml` verifies the Pure Safe Rust worker kernel.
- `pytest -q -W error` verifies Python/Rust parity, edge cases, and runnable examples (`examples/01_quickstart.py`, `examples/02_real_world_pipeline.py`, `examples/03_edge_cases_and_benchmark.py`).
- `[tool.mutmut]` targets `src/ste_writer/lint.py`.
- `ruff check .` (`line-length = 100`) and `mypy --strict` enforce static hygiene.

## Compatibility & Runtime Matrix

| Environment | Support | Notes |
| :--- | :--- | :--- |
| Python 3.10–3.13 | Primary | Zero third-party runtime dependencies (`dependencies = []`) |
| Rust Worker (`ste-writer-rs`) | Optional | `#![forbid(unsafe_code)]`, 4-byte BE length-prefixed UTF-8 stdio |
| Linux / macOS / Windows | Supported | Standard library + portable Rust crate |
| CI/CD Docs-as-Code | Supported | Deterministic `--json` output and exit codes |

## Detailed Rule Behavior & Edge Cases

- **YAML Frontmatter:** Leading `--- ... ---` blocks are stripped before sentence counting so metadata keys do not skew `ste_compliance_score`.
- **Fenced Code Blocks:** Triple-backtick blocks are skipped completely so Python/Rust/JSON snippets never trigger semicolon or word-length violations.
- **Inline Code & Headings:** Markdown headings and list prefixes are normalized in the same single pass so bulleted procedural steps are scored accurately.
- **Active Voice Allowlist:** Common adjectives ending in `-en`/`-ed` (such as `open`, `even`, `wooden`) are explicitly excluded from passive-voice flags.
- **Semicolon Splitting:** Each semicolon increments `semicolon_count` and recommends splitting the clause into two full-stop sentences.
- **AI Fluff Markers:** All 20 markers in `AI_FLUFF_MARKERS` are matched case-insensitively across normalized prose and reported in `ai_fluff_count`.
- **Zero Side Effects:** `ste-writer audit` is strictly read-only and never modifies input files on disk.
- **Deterministic Scoring:** Identical Markdown inputs produce identical scores across `ste-writer-rs` and pure-Python fallback.
- **Exit Codes:** Returns deterministic status suitable for GitHub Actions, GitLab CI, and pre-commit hooks.
- **Packaging:** Ships `py.typed` and passes `mypy --strict` across Python 3.10–3.13.
- **Mutation Testing:** `[tool.mutmut]` targets `src/ste_writer/lint.py` to confirm rule tests catch real logic faults.
- **Fuzzing:** Long-running Atheris fuzz tests are isolated behind the `fuzz_long` pytest marker.
- **IPC Safety:** Uses `shell=False` and validates every 4-byte big-endian frame length before reading payload bytes.
- **Offline Execution:** Zero outbound HTTP calls, zero API keys, and zero external telemetry.
- **Developer Ergonomics:** Supports both `ste-writer audit <file>` and shorthand `ste-writer <file>`.
