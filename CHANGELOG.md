# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html)
with secondary CalVer release tracking (`YYYY.MM.DD.N`).

## [1.1.2] - 2026-12-12

### Changed
- Standardized CI matrix, packaging floors, 5-tier smoke tests, and release hygiene.

## [1.1.1] - 2026-12-08

### Added
- Added `docs/spec.md` technical specification and `__version__ = "1.1.1"` in `src/ste_writer/__init__.py`.

### Changed
- Updated `pyproject.toml` description, maintainer metadata, and `README.md` with version badge, verified examples, architecture reference, and maintainer section.
- Patch-bumped package and Rust crate version to `1.1.1`.

## [1.1.0] - 2026-11-03 (CalVer: 2026.11.03.1)

### Changed
- Refactored `STELinter` with OOP structure and typed `AuditReport` dataclass.
- Added YAML frontmatter stripping at the top of markdown documents to prevent false-positive long sentence flags.
- Benchmarked at 5,000 sentences audited in <0.6s.

## [1.0.0] - 2026-11-02 (CalVer: 2026.11.02.1)

### Added
- Initial public open-source release of `ste-writer` (ASD-STE100 Issue 9 & Anti-AI Fluff Writing Linter).
- Structural linter checking sentence lengths (<=25 words) and passive voice under ASD-STE100.
- Anti-AI Fluff detector flagging 28 ubiquitous machine-generated prose markers.
- Improves clarity and eliminates ambiguity in specs, READMEs, and prompt engineering.
- Lightweight Python stdlib engine with zero external dependencies.
- Full PEP 517/621 packaging (`pyproject.toml`, `setup.py`, `MANIFEST.in`, `src/*/py.typed`).
- Native Kilo Code / Kilo integration (`.kilo/kilo.jsonc`, `.kilo/rules/`, `.kilocoderules`).
- Developer tooling: Ruff linter, Mypy strict typing, pre-commit hooks, GitHub Actions CI matrix (Python 3.10–3.13).
- Comprehensive stress benchmarks under extreme concurrency (`tests/test_stress.py`).
- One-line deployment script (`install.sh`).
- Permissive MIT License.
