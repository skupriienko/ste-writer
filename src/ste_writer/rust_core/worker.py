"""Persistent length-prefixed UTF-8 worker client for ste-writer-rs."""

from __future__ import annotations

import atexit
import json
import os
import shutil
import struct
import subprocess  # nosec B404
import threading
from pathlib import Path
from typing import Any

from ste_writer.rust_core.fallback import audit_text_fallback

_REPO_ROOT = Path(__file__).resolve().parents[3]
_WORKER_LOCK = threading.Lock()
_WORKER_PROC: subprocess.Popen[bytes] | None = None


def _find_rust_binary() -> Path | None:
    if os.environ.get("STE_WRITER_DISABLE_RUST") == "1":
        return None
    for candidate in (
        _REPO_ROOT / "rust" / "target" / "release" / "ste-writer-rs",
        _REPO_ROOT / "rust" / "target" / "debug" / "ste-writer-rs",
    ):
        if candidate.is_file() and os.access(candidate, os.X_OK):
            return candidate
    which_bin = shutil.which("ste-writer-rs")
    if which_bin:
        return Path(which_bin)
    return None


def is_rust_available() -> bool:
    """Return True if the compiled ste-writer-rs binary is available."""
    return _find_rust_binary() is not None


def _shutdown_worker() -> None:
    global _WORKER_PROC
    proc = _WORKER_PROC
    _WORKER_PROC = None
    if proc is not None and proc.poll() is None:
        try:
            proc.terminate()
            proc.wait(timeout=2)
        except (OSError, subprocess.TimeoutExpired):
            proc.kill()


atexit.register(_shutdown_worker)


def _get_or_start_worker() -> subprocess.Popen[bytes]:
    global _WORKER_PROC
    if _WORKER_PROC is not None and _WORKER_PROC.poll() is None:
        return _WORKER_PROC
    bin_path = _find_rust_binary()
    if bin_path is None:
        raise FileNotFoundError("ste-writer-rs binary not found")
    _WORKER_PROC = subprocess.Popen(  # nosec B603
        [str(bin_path), "--worker"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        shell=False,
    )
    return _WORKER_PROC


def _read_exact(stream: Any, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = stream.read(n - len(buf))
        if not chunk:
            raise EOFError("Unexpected EOF from ste-writer-rs worker")
        buf.extend(chunk)
    return bytes(buf)


def audit_text_via_rust(text: str, max_words: int = 25) -> dict[str, Any]:
    """Audit text using the persistent ste-writer-rs worker."""
    data = f"AUDIT\n{max_words}\n{text}".encode("utf-8", errors="replace")
    frame = struct.pack(">I", len(data)) + data
    with _WORKER_LOCK:
        proc = _get_or_start_worker()
        if proc.stdin is None or proc.stdout is None:
            raise RuntimeError("ste-writer-rs worker stdio unavailable")
        try:
            proc.stdin.write(frame)
            proc.stdin.flush()
            (resp_len,) = struct.unpack(">I", _read_exact(proc.stdout, 4))
            resp_bytes = _read_exact(proc.stdout, resp_len)
        except (OSError, EOFError, struct.error):
            _shutdown_worker()
            raise
    parsed: dict[str, Any] = json.loads(resp_bytes.decode("utf-8"))
    if not parsed.get("ok"):
        raise RuntimeError(parsed.get("error", "Unknown Rust worker error"))
    parsed.pop("ok", None)
    return parsed


def audit_text_kernel(text: str, max_words: int = 25) -> dict[str, Any]:
    """Audit text via Rust worker when available, otherwise pure-Python fallback."""
    if is_rust_available():
        try:
            return audit_text_via_rust(text, max_words=max_words)
        except (OSError, EOFError, RuntimeError, ValueError):
            pass
    return audit_text_fallback(text, max_words=max_words)
