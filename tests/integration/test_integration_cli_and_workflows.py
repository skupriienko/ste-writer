"""Integration tests for ste-writer CLI (both `ste-writer <file>` and `ste-writer audit <file>`)."""

from __future__ import annotations

import json
import subprocess  # nosec B404
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]


def _run_cli(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(  # nosec B603
        [sys.executable, "-m", "ste_writer.cli", *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_direct_file_and_audit_subcommand(tmp_path: Path) -> None:
    spec = tmp_path / "spec.md"
    spec.write_text(
        "Install the package; run the tests.\nThe module was verified by CI.\n",
        encoding="utf-8",
    )

    p1 = _run_cli([str(spec), "--json"])
    p2 = _run_cli(["audit", str(spec), "--json"])
    assert p1.returncode == 0
    assert p2.returncode == 0
    d1 = json.loads(p1.stdout)
    d2 = json.loads(p2.stdout)
    assert d1 == d2
    assert d1["semicolon_count"] == 1
    assert d1["passive_voice_count"] == 1


def test_cli_human_output_and_missing_file(tmp_path: Path) -> None:
    spec = tmp_path / "clean.md"
    spec.write_text("Write short sentences. Test every edge case.\n", encoding="utf-8")
    proc = _run_cli(["audit", str(spec), "--max-words", "20"])
    assert proc.returncode == 0
    assert "[RECEIPT] status=OK" in proc.stdout

    missing = _run_cli([str(tmp_path / "missing.md")])
    assert missing.returncode == 1
