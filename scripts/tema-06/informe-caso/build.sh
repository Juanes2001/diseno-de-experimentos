#!/usr/bin/env bash
# Informe del caso del tema 6 (robot Fanuc): recálculo → figuras → .docx → PDF de revisión → páginas del contenido y de
# las listas (segunda pasada) → verificación. Se ejecuta desde cualquier carpeta.
set -euo pipefail
cd "$(dirname "$0")"
PY=../../../.venv/bin/python; [ -x "$PY" ] || PY=python3
OUT=../../../exposicion-tema-06/informe-caso
NAME=Informe_Caso_Tema6_Robot_Fanuc
TMP="${TMPDIR_INFORME:-/tmp/claude-1000/-home-juanes-proyectos-diseno-de-experimentos/415d44ed-7128-452d-a020-4cbd8d3b865d/scratchpad/caso/tmp}"; mkdir -p "$TMP" "$OUT/datos"
$PY recalculo_caso_robot.py "$OUT/datos/recalculo_caso_robot.json" > "$OUT/datos/recalculo_caso_robot.txt"
$PY figuras_caso_robot.py "$OUT/datos/recalculo_caso_robot.json" "$OUT/figuras"
# Pasada 1: sin números de página; se convierte en el temporal para leer en qué página cae cada título, tabla y figura
$PY generar_informe_caso.py "$OUT/datos/recalculo_caso_robot.json" "$OUT/figuras" "$TMP/$NAME.docx"
soffice --headless --convert-to pdf --outdir "$TMP" "$TMP/$NAME.docx" > /dev/null 2>&1
$PY paginas_caso.py "$TMP/$NAME.pdf" "$TMP/$NAME.docx.claves.json" "$OUT/datos/paginas.json"
# Pasada 2: con las páginas en el contenido y las listas
$PY generar_informe_caso.py "$OUT/datos/recalculo_caso_robot.json" "$OUT/figuras" "$OUT/$NAME.docx" "$OUT/datos/paginas.json"
soffice --headless --convert-to pdf --outdir "$OUT" "$OUT/$NAME.docx" > /dev/null 2>&1
mv "$OUT/$NAME.docx.claves.json" "$OUT/datos/claves.json"
$PY paginas_caso.py "$OUT/$NAME.pdf" "$OUT/datos/claves.json" "$TMP/paginas2.json" > /dev/null
cmp -s "$OUT/datos/paginas.json" "$TMP/paginas2.json" && echo "paginación estable" || echo "AVISO: la paginación cambió entre pasadas; repetir build.sh"
$PY verifica_informe.py "$OUT/$NAME.docx" "$OUT/datos/recalculo_caso_robot.json" "$OUT/../TechnologyInterface-RepeatabilityandAccuracyofanIndustrialRobot.pdf"
