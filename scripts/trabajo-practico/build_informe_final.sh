#!/usr/bin/env bash
# Informe final del trabajo práctico: análisis (scipy) → HTML con figuras y KaTeX → PDF con Chrome (dos
# pasadas: la primera para leer en qué página cae cada título, figura y tabla; la segunda con el contenido
# y las listas numerados) → números de página estampados con pymupdf.
set -euo pipefail
cd "$(dirname "$0")"
PY=../../.venv/bin/python; [ -x "$PY" ] || PY=python3
OUT=../../trabajo-practico/informe-final
FIG=../../trabajo-practico/exposicion-17-oct/figuras
NAME=Informe_Final_Trabajo_Practico_Autocorrelador
mkdir -p "$OUT"
$PY analiza_medicion.py ../../trabajo-practico/medicion "$OUT/analisis_medicion.json" > /dev/null 2>&1
CHROME="/mnt/c/Program Files/Google/Chrome/Application/chrome.exe"
TMP=/mnt/c/Users/Public/informe-final-tmp; mkdir -p "$TMP"
imprimir() {  # $1 html → $2 pdf
  cp "$1" "$TMP/informe.html"
  "$CHROME" --headless=new --disable-gpu --no-first-run --user-data-dir='C:\Users\Public\informe-final-tmp\profile' \
    --no-pdf-header-footer --virtual-time-budget=60000 --print-to-pdf='C:\Users\Public\informe-final-tmp\informe.pdf' \
    "file:///C:/Users/Public/informe-final-tmp/informe.html" 2>/dev/null
  cp "$TMP/informe.pdf" "$2"
}
$PY render_informe_final.py "$OUT/analisis_medicion.json" ../../trabajo-practico/piloto/analisis_piloto.json "$FIG" "$OUT/$NAME.html"
imprimir "$OUT/$NAME.html" "$OUT/pasada1.pdf"
$PY paginas_informe.py "$OUT/pasada1.pdf" "$OUT/$NAME.html.claves.json" "$OUT/paginas.json"
$PY render_informe_final.py "$OUT/analisis_medicion.json" ../../trabajo-practico/piloto/analisis_piloto.json "$FIG" "$OUT/$NAME.html" "$OUT/paginas.json"
imprimir "$OUT/$NAME.html" "$OUT/pasada2.pdf"
$PY paginas_informe.py "$OUT/pasada2.pdf" "$OUT/$NAME.html.claves.json" "$OUT/paginas2.json" "$OUT/$NAME.pdf"
rm -f "$OUT/pasada1.pdf" "$OUT/pasada2.pdf" "$OUT/$NAME.html" "$OUT/$NAME.html.claves.json" "$OUT/paginas.json" "$OUT/paginas2.json"
rm -rf "$TMP"
echo "pdf: $OUT/$NAME.pdf"
