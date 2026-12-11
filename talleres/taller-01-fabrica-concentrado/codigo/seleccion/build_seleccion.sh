#!/usr/bin/env bash
# Documento de selección del diseño: figuras → HTML (KaTeX) → PDF con Chrome de Windows → números de página.
set -euo pipefail
cd "$(dirname "$0")"
PY=../../../../.venv/bin/python; [ -x "$PY" ] || PY=python3
OUT=../../seleccion-diseno.pdf
CHROME="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"
TMP=/mnt/c/Users/Public/seleccion-taller-tmp; mkdir -p "$TMP"
W=$(mktemp -d)
$PY figuras_seleccion.py "$W/fig"
$PY render_seleccion.py html "$W/fig" "$W/sel.html"
cp "$W/sel.html" "$TMP/sel.html"
"$CHROME" --headless=new --disable-gpu --no-first-run --user-data-dir='C:\Users\Public\seleccion-taller-tmp\profile' \
  --no-pdf-header-footer --virtual-time-budget=60000 --print-to-pdf='C:\Users\Public\seleccion-taller-tmp\sel.pdf' \
  "file:///C:/Users/Public/seleccion-taller-tmp/sel.html" 2>/dev/null
cp "$TMP/sel.pdf" "$W/sel.pdf"
$PY render_seleccion.py paginas "$W/sel.pdf" "$OUT"
rm -rf "$W" "$TMP"
echo "pdf: $OUT"
