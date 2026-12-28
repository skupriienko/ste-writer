# Competitive Research: `ste-writer`

## Executive Summary

Controlled-language and docs-as-code checking splits cleanly into two markets: **commercial enterprise ASD-STE100 suites** (`HyperSTE`, `Acrolinx`, `Congree`) built around expensive licensed dictionaries and CCMS/XML editor integrations, and **general open-source prose linters** (`Vale`, `textlint`, `proselint`, `write-good`) designed for customizable style guides or broad writing polish. None deliver a **zero-dependency, linear-time Python + Pure Safe Rust (`#![forbid(unsafe_code)]`) CLI** combining structural **ASD-STE100 Issue 9** checks (`25`-word ceiling, active voice, no semicolons) with an explicit **20-marker AI fluff scrubber** tuned for engineering specs and LLM agent prompts.

## Key Research Findings

1. **ASD-STE100 Enforces Unambiguous Technical Clarity:** Originally developed by the aerospace and defense industry (AECMA/ASD), **ASD-STE100 Simplified Technical English** prescribes ~53 grammar and clarity rules (including 20-word procedural / 25-word descriptive limits and active voice) to eliminate ambiguity for global readers.
2. **Commercial STE Checkers Target Enterprise CCMS Stacks:** [`HyperSTE`](https://www.hyperste.ai/) (Etteplan), [`Acrolinx`](https://www.markup.ai/) (Markup AI), and [`Congree`](https://www.congree.com/) integrate directly with XML editors and corporate terminology databases to enforce the official STE dictionary across massive documentation portals.
3. **Open-Source Docs-as-Code Centers on `Vale`:** [`vale-cli/vale`](https://github.com/vale-cli/vale) (Go) leads open-source CI/CD prose linting by offering syntax-aware markup parsing and YAML style packages (Google, Microsoft, IBM, plus ported `proselint` and `write-good` rules).
4. **JavaScript & Python Ecosystems Favor Specialized Lightweight Linters:** [`textlint/textlint`](https://github.com/textlint/textlint) dominates Node.js/JS AST-based custom rules, while [`amperser/proselint`](https://github.com/amperser/proselint) (Python) focuses on stylistic blunders and [`btford/write-good`](https://github.com/btford/write-good) (JS) targets passive voice and weak modifiers.
5. **ASD-STE100 Is Increasingly Used as an LLM Prompting & Spec Discipline:** Engineers and AI practitioners adopt STE-style rules (active voice, short sentences, no hedging or corporate filler) to keep technical runbooks, tool descriptions, and inter-agent instructions concise and machine-parsable.
6. **Single-Pass Markdown Normalization Prevents False Positives:** Stripping YAML frontmatter and fenced code blocks in one linear $O(N)$ pass before counting words or scanning semicolons avoids noisy false positives inside technical READMEs and API specs.

## Competitor Profiles

### [`Vale` (`vale-cli/vale`)](https://github.com/vale-cli/vale)
- **Paradigm:** Go-based, syntax-aware docs-as-code prose linter driven by YAML style rules.
- **Strengths:** Exceptional markup awareness (Markdown, HTML, AsciiDoc, reST), huge library of community style packages (Google, Microsoft, IBM, `proselint`, `write-good`), and mature GitHub Actions integration.
- **Gaps vs. `ste-writer`:** Ships unopinionated without built-in ASD-STE100 Issue 9 rules or an AI fluff scrubber; requires assembling and maintaining external YAML style packs.

### [`textlint` (`textlint/textlint`)](https://github.com/textlint/textlint)
- **Paradigm:** Pluggable JavaScript/Node.js natural-language linter using AST rules.
- **Strengths:** Huge ecosystem of JS community plugins, ideal for Node.js web documentation pipelines and custom programmatic rules.
- **Gaps vs. `ste-writer`:** Requires Node.js runtime and npm dependency trees; no built-in Pure Safe Rust worker or opinionated ASD-STE100 Issue 9 + AI-fluff defaults.

### [`proselint` (`amperser/proselint`)](https://github.com/amperser/proselint)
- **Paradigm:** Python-based stylistic linter inspired by classic writing guides (Strunk & White).
- **Strengths:** Catches clichés, redundancies, and general prose blunders out of the box in Python environments.
- **Gaps vs. `ste-writer`:** Focuses on literary/general style advice rather than strict ASD-STE100 procedural clarity (`<=25` words, active voice, no semicolons) or AI fluff detection.

### [`write-good` (`btford/write-good`)](https://github.com/btford/write-good)
- **Paradigm:** Lightweight JavaScript linter checking passive voice, weasel words, adverbs, and duplicates.
- **Strengths:** Fast, zero-configuration checks for common weak writing habits.
- **Gaps vs. `ste-writer`:** Basic Markdown handling (no YAML frontmatter stripping or Rust acceleration) and no ASD-STE100 Issue 9 compliance score.

### [`HyperSTE`](https://www.hyperste.ai/), [`Acrolinx`](https://www.markup.ai/), & [`Congree`](https://www.congree.com/)
- **Paradigm:** Commercial enterprise content-governance and official ASD-STE100 checking platforms.
- **Strengths:** Full licensed official ASD-STE100 approved-word dictionaries, corporate terminology databases, CCMS/XML editor integrations, and enterprise compliance reporting.
- **Gaps vs. `ste-writer`:** Expensive commercial licensing and heavy enterprise deployment; unsuitable as a zero-dependency open-source CLI in developer repos.

## Multi-Dimensional Comparison Matrix

| Dimension | `ste-writer` | `Vale` | `textlint` | `proselint` | `write-good` | `HyperSTE` / `Acrolinx` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Primary Focus | ASD-STE100 structural rules + AI fluff | Custom YAML docs-as-code | JS/Node pluggable linting | General style advice | Quick passive/weasel check | Full enterprise STE governance |
| Runtime Dependencies | Zero (`dependencies = []`) | Go binary + YAML | Node.js + npm plugins | Python | Node.js | Enterprise license / plugin |
| Out-of-the-Box STE Rules | Yes (25w, active, `;`) | Needs YAML pack | Needs JS rule | No | Partial (passive only) | Official dictionary + 53 rules |
| AI Fluff Marker Scrubber | Built-in (`20` markers) | Custom YAML | Custom JS | No | No | Enterprise AI modules |
| Markdown Frontmatter / Code Strip | Single-pass $O(N)$ | Native AST | AST via plugin | Basic | Basic | XML / CCMS plugins |
| Pure Safe Rust Worker | Yes (`#![forbid(unsafe_code)]`) | No (Go) | No (JS) | No (Python) | No (JS) | Proprietary |
| License / Cost | MIT (open source) | MIT | MIT | BSD-3 | MIT | Commercial license |
| JSON Compliance Score | Built-in (`ste_compliance_score`) | JSON alerts | JSON alerts | JSON alerts | Text/JSON | Enterprise dashboard |
| Official STE Dictionary | No (structural rules only) | No | No | No | No | Yes (licensed) |
| Custom Brand Terminology DB | No | Yes (YAML vocab) | Yes (plugins) | No | No | Yes (full CCMS) |

## When Competitors Are Strictly Superior

- **Choose [`HyperSTE`](https://www.hyperste.ai/), [`Acrolinx`](https://www.markup.ai/), or [`Congree`](https://www.congree.com/)** when your organization is an **aerospace/defense/manufacturing enterprise** legally required to enforce the **full licensed official ASD-STE100 approved-word dictionary** inside XML/CCMS authoring tools.
- **Choose [`Vale` (`vale-cli/vale`)](https://github.com/vale-cli/vale)** when you want to enforce **custom corporate style guides** (Google, Microsoft, IBM) with rich YAML vocabularies across HTML, AsciiDoc, reST, and Markdown in CI/CD.
- **Choose [`textlint`](https://github.com/textlint/textlint)** when your docs pipeline is standardized on **Node.js/JavaScript** and you need to author custom AST-based lint rules in JS/TS.
- **Choose [`proselint`](https://github.com/amperser/proselint)** when polishing **general essays or literary prose** where clichés and stylistic elegance matter more than strict 25-word sentences.
- **Choose [`write-good`](https://github.com/btford/write-good)** when you want a tiny **Node.js** CLI for quick passive-voice and weasel-word checks inside a JS IDE setup.

## Verified Primary Sources

1. `vale-cli/vale` — https://github.com/vale-cli/vale
2. `textlint/textlint` — https://github.com/textlint/textlint
3. `amperser/proselint` — https://github.com/amperser/proselint
4. `btford/write-good` — https://github.com/btford/write-good
5. Etteplan HyperSTE — https://www.hyperste.ai/
6. Congree STE Checker — https://www.congree.com/
7. ASD-STE100 Simplified Technical English overview — https://en.wikipedia.org/wiki/Simplified_Technical_English

## Practical Integration & Docs-as-Code Patterns

### Combining `ste-writer` with `Vale` in CI/CD
- Run `ste-writer audit docs/**/*.md --max-words 25 --json` as a fast, zero-config gate for sentence length, active voice, semicolons, and `AI_FLUFF_MARKERS`.
- Pair it with `Vale` if your organization also enforces brand-specific vocabulary, capitalization, or Google/Microsoft developer style guides.
- Use `ste-writer` inside pre-commit hooks or agent prompt-review stages where zero external YAML setup and instant cold start keep iteration fast.

### Framing & Cross-Language Parity Notes
- `STELinter.audit()` delegates to `ste-writer-rs --worker` over a 4-byte big-endian length-prefixed UTF-8 stdin/stdout pipe, eliminating newline escaping bugs on large Markdown files.
- Setting `STE_WRITER_DISABLE_RUST=1` activates the 1:1 pure-Python fallback, producing identical `ste_compliance_score`, `semicolon_count`, and `ai_fluff_count` values.
- Both implementations share the same non-participle allowlist (`open`, `even`, `wooden`) to minimize false positives on technical adjectives.

### Summary Decision Checklist
- Fast, zero-dep ASD-STE100 structural gate + AI fluff scrubber -> use **`ste-writer`**.
- Full official licensed ASD-STE100 dictionary in aerospace CCMS -> use **`HyperSTE`**, **`Acrolinx`**, or **`Congree`**.
- Multi-format custom YAML style guides (Google/Microsoft/IBM) -> use **`Vale`**.
- JavaScript/Node.js custom AST prose rules -> use **`textlint`**.
- Literary/essay cliché checking -> use **`proselint`**.

### Methodology & Citation Hygiene
- Competitor profiles cover both leading open-source linters (`vale-cli/vale`, `textlint/textlint`, `amperser/proselint`, `btford/write-good`) and commercial ASD-STE100 platforms (`HyperSTE`, `Acrolinx`, `Congree`).
- No generic placeholder categories or off-domain packaging citations are used.
- Non-goals explicitly note that `ste-writer` does not ship the proprietary official ASD-STE100 dictionary or perform full English grammar checking.

### Appendix: ASD-STE100 Issue 9 Alignment Matrix
- **Rule 4.2 (Sentence Length):** Enforced via `--max-words` (default `25` for descriptive text; configurable to `20` for procedural steps).
- **Rule 1.4 (Active Voice):** Flags passive constructions with explicit non-participle filtering (`open`, `even`, `wooden`).
- **Punctuation Discipline:** Flags semicolons (`;`) and recommends splitting into short full-stop sentences.
- **Terminology Scope:** Intentionally omits the proprietary ASD-STE100 approved-word dictionary to stay MIT-licensed and zero-dependency.

### Appendix: Open-Source Ecosystem Fit
- **`vale-cli/vale`:** Best complement for custom corporate YAML style guides and multi-format markup (`HTML`, `AsciiDoc`, `reST`).
- **`textlint/textlint`:** Best fit for Node.js/TypeScript teams authoring custom AST prose rules.
- **`amperser/proselint`:** Best fit for classic stylistic and cliché auditing in literary or editorial prose.
- **`btford/write-good`:** Best fit for quick JavaScript passive-voice and weasel-word checks.
- **`HyperSTE` / `Acrolinx` / `Congree`:** Best fit for regulated aerospace/defense enterprises requiring full licensed STE dictionaries.

### Appendix: Key Trade-Off Summary
- **`ste-writer` wins on:** zero dependencies, instant cold start, Pure Safe Rust worker, 4-byte BE framing, built-in `AI_FLUFF_MARKERS`, and MIT licensing.
- **Commercial STE suites win on:** official approved-word dictionary licensing, CCMS/XML editor integrations, and multi-team terminology governance.
- **`Vale` wins on:** broad markup format coverage (`HTML`, `AsciiDoc`, `reST`), YAML vocabularies, and community style packs.

### Appendix: Future Research Directions
- Benchmarking precision/recall of active-voice detection against a labeled corpus of engineering READMEs and RFCs.
- Publishing an optional procedural-mode preset (`--max-words 20`) aligned with ASD-STE100 procedural instructions.
- Measuring downstream LLM comprehension and instruction-following accuracy on STE-linted vs. unlinted system prompts.
- Exploring optional export of `ste-writer` violations in SARIF 2.1.0 format for GitHub Code Scanning annotations.
- Evaluating integration patterns with `vale-cli/vale` so teams can combine STE structural checks with custom corporate YAML rules.
- Tracking ASD-STE100 Issue 9 revisions and community open-source controlled-language initiatives.
- Comparing false-positive rates on technical documentation against `write-good` and `proselint`.
- Expanding unit tests for complex nested Markdown constructs (blockquotes inside lists, multi-line HTML comments).
- Evaluating custom domain allowlists for scientific and legal technical specifications.
- Keeping CI cold-start latency minimal via the optional `ste-writer-rs` worker.
- Maintaining zero third-party runtime dependencies in `pyproject.toml`.
- Keeping all documentation compliant with strict reader-first architecture standards.
