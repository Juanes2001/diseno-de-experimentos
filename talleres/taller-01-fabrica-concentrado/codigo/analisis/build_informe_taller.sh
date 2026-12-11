#!/usr/bin/env bash
# Informe del taller «Fábrica de Concentrado para Animales»:
# análisis (analisis_robusto.py) → HTML con figuras y KaTeX → PDF con Chrome de Windows en dos pasadas
# (la primera para leer en qué página cae cada título, tabla y figura; la segunda con el contenido y las listas numerados)
# → números de página con PyMuPDF → verificación de cifras.
# Salida: talleres/taller-01-fabrica-concentrado/informe-taller.pdf
set -euo pipefail
cd "$(dirname "$0")"
PY=../../../../.venv/bin/python; [ -x "$PY" ] || PY=python3
TALLER=../..
OUT="$TALLER/informe-taller.pdf"
JSON=resultados_analisis.json
$PY analisis_robusto.py "$TALLER/hoja-captura-corridas.xlsx" "$JSON" > /dev/null
CHROME="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"
TMP=/mnt/c/Users/Public/informe-taller-tmp; mkdir -p "$TMP"
W=$(mktemp -d)
imprimir() {  # $1 html → $2 pdf
  cp "$1" "$TMP/informe.html"
  "$CHROME" --headless=new --disable-gpu --no-first-run --user-data-dir='C:\Users\Public\informe-taller-tmp\profile' \
    --no-pdf-header-footer --virtual-time-budget=60000 --print-to-pdf='C:\Users\Public\informe-taller-tmp\informe.pdf' \
    "file:///C:/Users/Public/informe-taller-tmp/informe.html" 2>/dev/null
  cp "$TMP/informe.pdf" "$2"
}
$PY render_informe_taller.py html "$JSON" "$W/informe.html"
imprimir "$W/informe.html" "$W/pasada1.pdf"
$PY render_informe_taller.py paginas "$W/pasada1.pdf" "$W/informe.html.claves.json" "$W/paginas.json"
$PY render_informe_taller.py html "$JSON" "$W/informe.html" "$W/paginas.json"
imprimir "$W/informe.html" "$W/pasada2.pdf"
$PY render_informe_taller.py paginas "$W/pasada2.pdf" "$W/informe.html.claves.json" "$W/paginas2.json" "$OUT"
# la segunda pasada debe dar las mismas páginas que la primera (si cambian, el contenido y las listas quedaron desfasados)
cmp -s "$W/paginas.json" "$W/paginas2.json" || { echo "AVISO: las páginas cambiaron entre pasadas; repetir el build"; }
rm -rf "$W" "$TMP"
$PY verificar_informe_taller.py "$JSON" "$OUT"
echo "pdf: $OUT"
