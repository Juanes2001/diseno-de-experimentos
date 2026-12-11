#!/usr/bin/env bash
# Informe final del trabajo práctico en Word (.docx, Normas ICONTEC) a partir del mismo render que produce el PDF
# (render_informe_final.py + analisis_medicion.json + analisis_piloto.json): genera el .docx, lo convierte a PDF de
# revisión con soffice (en una carpeta temporal) y verifica estructura, cifras, texto y formato frente al original.
#
# AVISO: NO sobrescribe trabajo-practico/informe-final/Informe_Final_Trabajo_Practico_Autocorrelador.docx si ya existe,
# porque el .docx se edita a mano en Word y regenerarlo borraría esos cambios. Para regenerarlo a propósito:
#   ./build_informe_final_docx.sh --forzar      (conviene copiar antes el archivo editado)
# No toca el PDF del informe (se comprueba su md5 antes y después).
set -euo pipefail
cd "$(dirname "$0")"
PY=../../.venv/bin/python; [ -x "$PY" ] || PY=python3
OUT=../../trabajo-practico/informe-final
NAME=Informe_Final_Trabajo_Practico_Autocorrelador
PDF="$OUT/$NAME.pdf"
MD5_ANTES=$(md5sum "$PDF" | cut -d' ' -f1)
TMP=$(mktemp -d)
trap 'rm -rf "$TMP"' EXIT
$PY generar_informe_final_docx.py --pdf-revision "$TMP/revision-docx.pdf" "$@"
$PY verificar_informe_final_docx.py "$OUT/$NAME.docx" "$TMP/revision-docx.pdf" --md5-pdf "$MD5_ANTES"
echo "md5 del PDF antes: $MD5_ANTES | después: $(md5sum "$PDF" | cut -d' ' -f1)"
