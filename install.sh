#!/usr/bin/env bash
# One-liner installer for ste-writer
set -euo pipefail

echo "==> Installing ste-writer in editable mode..."
python3 -m pip install --upgrade pip
python3 -m pip install -e .

echo "==> Verifying installation of ste-writer..."
ste-writer --help >/dev/null

echo "==> Installation complete! Run 'ste-writer --help' to get started."
