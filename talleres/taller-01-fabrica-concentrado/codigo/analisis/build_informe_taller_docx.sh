#!/usr/bin/env bash
# Informe del taller en Word (.docx, Normas ICONTEC) a partir del mismo render que produce el PDF
# (render_informe_taller.py + resultados_analisis.json): genera el .docx, lo convierte a PDF de revisión con soffice
# y verifica cifras, estructura y texto.
#
# AVISO: NO sobrescribe talleres/taller-01-fabrica-concentrado/informe-taller.docx si ya existe, porque el .docx se edita
# a mano en Word y regenerarlo borraría esos cambios. Para regenerarlo a propósito: ./build_informe_taller_docx.sh --forzar
# (conviene copiar antes el archivo editado). No toca informe-taller.pdf.
set -euo pipefail
cd "$(dirname "$0")"
PY=../../../../.venv/bin/python; [ -x "$PY" ] || PY=python3
$PY generar_informe_taller_docx.py "$@"
$PY verificar_informe_taller_docx.py ../../informe-taller.docx ../../informe-taller-docx.pdf
