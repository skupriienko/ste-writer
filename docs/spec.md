# ste-writer Technical Specification

## 1. Overview
`ste-writer` is a linear-time ($O(N)$) static prose linter that enforces ASD-STE100 Issue 9 technical clarity rules and detects 20 AI-generated fluff markers in Markdown, specifications, and agent prompts.

## 2. Architecture
- **Python Frontend (`src/ste_writer/`)**:
  - `STELinter(max_words: int = 25)`: Main linter class exposing `.audit(text: str) -> AuditReport` and `.split_sentences(text: str) -> list[str]`.
  - `AuditReport`: Frozen dataclass containing `total_sentences`, `oversized_sentences_count`, `passive_voice_count`, `ai_fluff_count`, `semicolon_count`, `ste_compliance_score`, and detailed violation lists (`oversized`, `passives`, `ai_fluff`, `semicolons`).
  - `audit_text(text: str, max_words: int = 25) -> dict[str, Any]`: Functional wrapper returning `AuditReport.to_dict()`.
  - `cli.py`: CLI entrypoint (`ste-writer`) supporting both `ste-writer <file>` and `ste-writer audit <file>` with `--max-words` and `--json`.
- **Rust Kernel (`rust/src/lib.rs`, crate `ste-writer-rs`)**:
  - Compiled with `#![forbid(unsafe_code)]`.
  - Communicates with Python via `ste-writer-rs --worker` over a 4-byte big-endian length-prefixed UTF-8 stdin/stdout pipe.
  - Pure-Python 1:1 fallback (`src/ste_writer/rust_core/fallback.py`) activates automatically if the binary is absent or `STE_WRITER_DISABLE_RUST=1` is set.

## 3. Preprocessing & Rules
1. **Markdown Normalization**: Strips leading YAML frontmatter (`--- ... ---`), fenced code blocks (` ``` `), Markdown headings (`#`), horizontal rules (`---`), and bullet/numbered list prefixes before sentence segmentation.
2. **Sentence Length (ASD-STE100 Rule 4.2)**: Flags sentences exceeding `max_words` (default `25`).
3. **Active Voice (ASD-STE100 Rule 1.4)**: Flags auxiliary (`is`, `are`, `was`, `were`, `be`, `been`, `being`) followed by `-ed` or `-en` participles while excluding `NON_PARTICIPLES` (`open`, `even`, `wooden`, `speed`, `need`, etc.).
4. **Semicolon Prohibition (ASD-STE100)**: Flags `;` characters and increments `semicolon_count`.
5. **Anti-AI Fluff Scrubber**: Detects 20 single-word and multi-word AI buzzword markers (`delve`, `tapestry`, `testament`, `seamless`, `robust`, `holistic`, etc.).
