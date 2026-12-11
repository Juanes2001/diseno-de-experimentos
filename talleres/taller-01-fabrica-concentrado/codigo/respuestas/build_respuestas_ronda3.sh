#!/usr/bin/env bash
# PDF de respuestas a los comentarios, ronda 3: figuras → HTML (KaTeX) → PDF con Chrome de Windows → números de página.
set -euo pipefail
cd "$(dirname "$0")"
PY=../../../../.venv/bin/python; [ -x "$PY" ] || PY=python3
OUT=../../respuestas-comentarios-informe-ronda3.pdf
CHROME="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"
TMP=/mnt/c/Users/Public/respuestas-taller-ronda3-tmp; mkdir -p "$TMP"
W=${SCRATCH_RESP:-$(mktemp -d)}; mkdir -p "$W"
$PY calculos_ronda3.py > /dev/null
$PY figuras_respuestas_ronda3.py "$W/fig"
$PY render_respuestas_ronda3.py html "$W/fig" "$W/resp.html"
cp "$W/resp.html" "$TMP/resp.html"
"$CHROME" --headless=new --disable-gpu --no-first-run --user-data-dir='C:\Users\Public\respuestas-taller-ronda3-tmp\profile' \
  --no-pdf-header-footer --virtual-time-budget=60000 --print-to-pdf='C:\Users\Public\respuestas-taller-ronda3-tmp\resp.pdf' \
  "file:///C:/Users/Public/respuestas-taller-ronda3-tmp/resp.html" 2>/dev/null
cp "$TMP/resp.pdf" "$W/resp.pdf"
$PY render_respuestas_ronda3.py paginas "$W/resp.pdf" "$OUT"
rm -rf "$TMP"
echo "pdf: $OUT"
