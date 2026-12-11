#!/usr/bin/env bash
# Plan experimental del taller: plan-experimental.md → HTML (KaTeX) → PDF con Chrome de Windows → números de página.
set -euo pipefail
cd "$(dirname "$0")"
PY=../../../.venv/bin/python; [ -x "$PY" ] || PY=python3
MD=../plan-experimental.md
OUT=../plan-experimental.pdf
CHROME="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"
TMP=/mnt/c/Users/Public/plan-taller-tmp; mkdir -p "$TMP"
W=$(mktemp -d)
$PY render_plan.py "$MD" "$W/plan.html"
cp "$W/plan.html" "$TMP/plan.html"
"$CHROME" --headless=new --disable-gpu --no-first-run --user-data-dir='C:\Users\Public\plan-taller-tmp\profile' \
  --no-pdf-header-footer --virtual-time-budget=60000 --print-to-pdf='C:\Users\Public\plan-taller-tmp\plan.pdf' \
  "file:///C:/Users/Public/plan-taller-tmp/plan.html" 2>/dev/null
cp "$TMP/plan.pdf" "$W/plan.pdf"
$PY render_plan.py paginas "$W/plan.pdf" "$OUT"
rm -rf "$W" "$TMP"
echo "pdf: $OUT"
