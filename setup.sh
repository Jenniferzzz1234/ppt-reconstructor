#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -m venv .venv
.venv/bin/python -m pip install -r scripts/requirements.txt
if [ "${1:-}" = "--ocr" ]; then
  npm install --prefix scripts --no-audit --no-fund --ignore-scripts
fi
.venv/bin/python smoke_test.py
