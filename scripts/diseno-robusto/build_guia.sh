#!/usr/bin/env bash
# Guía «Diseños robustos: teoría para estudiar»: figuras (matplotlib) → HTML con KaTeX → PDF con Chrome
# (dos pasadas: la primera para leer en qué página cae cada título; la segunda con el contenido numerado)
# → números de página estampados con pymupdf.
set -euo pipefail
cd "$(dirname "$0")"
PY=../../.venv/bin/python; [ -x "$PY" ] || PY=python3
OUT=../../notas/diseno-robusto
NAME=Teoria_Disenos_Robustos
mkdir -p "$OUT"
CHROME="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"
TMP=/mnt/c/Users/Public/guia-robusto-tmp; mkdir -p "$TMP"
W=$(mktemp -d)
imprimir() {  # $1 html → $2 pdf
  cp "$1" "$TMP/guia.html"
  "$CHROME" --headless=new --disable-gpu --no-first-run --user-data-dir='C:\Users\Public\guia-robusto-tmp\profile' \
    --no-pdf-header-footer --virtual-time-budget=60000 --print-to-pdf='C:\Users\Public\guia-robusto-tmp\guia.pdf' \
    "file:///C:/Users/Public/guia-robusto-tmp/guia.html" 2>/dev/null
  cp "$TMP/guia.pdf" "$2"
}
$PY render_guia.py html "$W/guia.html"
imprimir "$W/guia.html" "$W/pasada1.pdf"
$PY render_guia.py paginas "$W/pasada1.pdf" "$W/guia.html.claves.json" "$W/paginas.json"
$PY render_guia.py html "$W/guia.html" "$W/paginas.json"
imprimir "$W/guia.html" "$W/pasada2.pdf"
$PY render_guia.py paginas "$W/pasada2.pdf" "$W/guia.html.claves.json" "$W/paginas2.json" "$OUT/$NAME.pdf"
rm -rf "$W" "$TMP"
echo "pdf: $OUT/$NAME.pdf"
