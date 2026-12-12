#!/usr/bin/env bash
# PDF de respuestas a los comentarios de pregunta del informe final: HTML (KaTeX) → PDF con Chrome de Windows.
set -euo pipefail
cd "$(dirname "$0")"
PY=../../.venv/bin/python; [ -x "$PY" ] || PY=python3
OUT=../../trabajo-practico/informe-final
CHROME="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"
TMP=/mnt/c/Users/Public/respuestas-informe-tmp; mkdir -p "$TMP"
$PY render_respuestas_comentarios_informe.py "$OUT/analisis_medicion.json" "$TMP/resp.html"
"$CHROME" --headless=new --disable-gpu --no-first-run --user-data-dir='C:\Users\Public\respuestas-informe-tmp\profile' \
  --no-pdf-header-footer --virtual-time-budget=60000 --print-to-pdf='C:\Users\Public\respuestas-informe-tmp\resp.pdf' \
  "file:///C:/Users/Public/respuestas-informe-tmp/resp.html" 2>/dev/null
cp "$TMP/resp.pdf" "$OUT/respuestas-comentarios-informe-final.pdf"
rm -rf "$TMP"
echo "pdf: $OUT/respuestas-comentarios-informe-final.pdf"
