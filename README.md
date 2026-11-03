# ste-writer

[![CI](https://github.com/skupriienko/ste-writer/actions/workflows/ci.yml/badge.svg)](https://github.com/skupriienko/ste-writer/actions)
[![Kilo Code Compatible](https://img.shields.io/badge/Kilo%20Code-Compatible-6366f1.svg)](https://kilo.org)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Style: Ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Types: Mypy](https://img.shields.io/badge/types-mypy-blue.svg)](https://mypy-lang.org/)

> **ASD-STE100 Issue 9 & Anti-AI Fluff Writing Linter for Unambiguous Prompts and Specs**  
> Dual-engine text sanitizer: enforces aerospace Simplified Technical English (<=25 words/sentence, active voice) and scrubs 20 machine AI fluff markers.

---

## 🚀 Key Highlights

- **ASD-STE100 Issue 9 Rules:** Enforces sentence word limits (Rule 4.2), flags passive constructions (Rule 1.4), and recommends full stops over semicolons.
- **Anti-AI Fluff Scrubber:** Detects 20 machine buzzwords (*delve, tapestry, testament, crucial, robust, seamless, elevate, holistic*).
- **Markdown & Frontmatter Aware:** Strips YAML frontmatter and code blocks automatically to eliminate false-positive sentence length violations.
- **Native AI Tooling Integration:** Official first-class configuration for **Kilo Code**, **Claude Code**, **Cursor**, **Windsurf**, and **GitHub Copilot**.
- **Determinism & Performance:** Benchmarked auditing 5,000 sentences in <0.3s.

---

## ⚡ Architecture & Workflow

```mermaid
flowchart TD
    Doc["Input Text / Markdown (.md)"] --> Parser["STELinter.split_sentences()"]
    Parser --> StripFM["Strip YAML Frontmatter & Code Blocks"]
    StripFM --> RuleEngine["Rule Verification Engine"]
    
    RuleEngine --> WordCap{"Words > 25? (Rule 4.2)"}
    RuleEngine --> PassiveCheck{"Passive Voice? (Rule 1.4)"}
    RuleEngine --> FluffCheck{"AI Fluff Marker?"}
    
    WordCap --> Aggregator["AuditReport / Scorecard"]
    PassiveCheck --> Aggregator
    FluffCheck --> Aggregator
    
    Aggregator --> Output["Compliance Score (0-100) & Violation Digest"]
```

---

## 📦 Installation

```bash
# Clone and install in editable mode
git clone https://github.com/skupriienko/ste-writer.git
cd ste-writer
bash install.sh
```

Or install via `pip`:
```bash
pip install -e .
```

---

## 🛠️ CLI Usage

```bash
# Audit a prompt or specification file
ste-writer audit path/to/spec.md

# Set custom max words per sentence
ste-writer audit path/to/spec.md --max-words 20

# Output structured JSON for automated CI/CD linting
ste-writer audit path/to/spec.md --json
```

---

## 🐍 Python API

```python
from ste_writer import STELinter, audit_text, AuditReport

# High-level dictionary audit
result = audit_text("The system was deployed by the script seamlessly.")
print(f"Score: {result['ste_compliance_score']}/100")
print(f"Passive voice detected: {result['passive_voice_count']}")
print(f"AI fluff markers: {result['ai_fluff_count']}")

# OOP Class instance
linter = STELinter(max_words=25)
report: AuditReport = linter.audit("Write concise code. Test all edge cases.")
print(f"Clean pass: {report.ste_compliance_score == 100.0}")
```

---

## 🤖 AI Tools Compatibility Matrix

| AI Environment | Integration Type | Path / Configuration |
| :--- | :--- | :--- |
| **Kilo / KiloCode** | Native Rules & Tools | `.kilo/kilo.jsonc` & `.kilo/rules/ste-writer.md` |
| **Cursor** | Project Rules | `.cursorrules` / `.kilo/rules/` |
| **Claude Code** | CLI & Sub-loops | Direct tool call via `ste-writer` |
| **Windsurf** | Agent Rules | `.windsurfrules` |
| **Aider / Copilot** | CLI Utilities | Standard shell execution |

---

## 🧪 Testing & Stress Benchmarks

```bash
# Run pytest stress test suite (5,000 sentences audited in <0.3s)
pytest -v tests/test_stress.py
```

---

## 📄 License

MIT © [Serhii Kupriienko](https://github.com/skupriienko)
