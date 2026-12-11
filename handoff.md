# Handoff · 2026-12-09

Curso Diseño de Experimentos Avanzados (UNAL, 2026-II). Equipo: Juan Esteban Rodríguez Ochoa y Sebastián Zapata
Henao. Leer primero `CLAUDE.md` (reglas, reparto entre agentes), después este archivo y la entrada del 9 dic de
`notas/bitacora-sesiones.md`. Handoff anterior: `handoffs/handoff-2026-11-23.md`.

## 1. Objetivo

- Tanda del 25 nov al 7 dic: resolver y pulir el **taller** «Fábrica de Concentrado para Animales» (20 %), con
  varias rondas de comentarios de Juan Esteban sobre el Word. Juan Esteban informó el 8 dic que **ya lo entregó**.
- Lo que sigue: **informe final del trabajo práctico** (doc ICONTEC, 15 %) y su **exposición** (ppt, 20 %), ambos
  para el **sábado 12 dic 2026**, a doe_unal@yahoo.com.

## 2. En qué estado terminó todo

**Taller (entregado según el usuario; no verificado qué versión envió).**
- Archivo del repo: `talleres/taller-01-fabrica-concentrado/informe-taller.docx`, versión v15 (45 págs. en
  LibreOffice, sin comentarios). PDF de revisión: `informe-taller-v15-revision.pdf` en la misma carpeta.
- La última orden, «Elimina la sección 4.9 completa», **no se aplicó en el repo**: el docx del repo todavía tiene
  la 4.9 «Contraste con información externa» y la 4.10 «Corridas de confirmación». Si el usuario la quitó en su
  copia antes de enviar, el repo no lo refleja. El 9 dic había un archivo de bloqueo `~$forme-taller.docx`
  (documento abierto en Word).
- Diseño 2^(6−1), resolución VI, 32 corridas, I = ABCDET; objetivo 460 ± 20. Modelo reducido (A, D, E, T, AD):
  b0 418,73; coeficientes 13,89; −3,61; −11,72; −43,84; 4,56; MSE 82,06 con 26 gl; S 9,06; R² 97,17 %;
  R² ajustado 96,62 %. Lenth: ME 7,78; SME 14,80.
- Mejor combinación = condiciones actuales (48,3 % dentro de tolerancia; 462,57 con T bajo y 374,88 con T alto).
- Corridas de confirmación 33–38 (T alto, B 60, C 80): 433,62; 383,20; 415,98; 410,14; 429,43; 388,19.
  Intervalos de predicción 95 %: centro 374,88 [355,69; 394,08]; A 4 % 419,90 [398,07; 441,74]; A 5 % 438,36
  [414,17; 462,55]. Curvatura: F0 3,55; P 0,200. t de dos muestras: diferencia 80,09; t0 11,41; 2 gl; P 0,008;
  IC [49,88; 110,31].
- Supuestos: Shapiro-Wilk W 0,983, P 0,880; Levene modificada y Bartlett por factor (P mínimos 0,117 y 0,126);
  Durbin-Watson d 2,48 (dL 1,11; dU 1,82). Efectos de dispersión: se apartan BT, DT, C y BD (indicio, sin prueba
  formal).
- Matriz de selección: ocho criterios, pesos 26, 16, 10, 10, 16, 10, 6, 6; totales D1 4,68; D2 4,62; D3 4,52;
  D4 4,41; D5 3,30.

**Informe final del trabajo práctico (existe, sin revisar por el usuario).**
- `trabajo-practico/informe-final/Informe_Final_Trabajo_Practico_Autocorrelador.docx` y `.pdf` (45 págs.),
  generados el 4 dic; `analisis_medicion.json` al lado. Mismo formato de página que el taller (carta, márgenes
  3/4/3/2 cm, Arial, ecuaciones nativas, índice y listas como campos).
- Estructura distinta a la del taller: preliminares, introducción (planteamiento, justificación, objetivos,
  alcance), 1. Marco teórico, 2. Metodología, 3. Resultados (supuestos en 3.3), 4. Discusión, conclusiones,
  recomendaciones, bibliografía, anexos A–C. El taller sigue el orden exigido por el curso.
- Cifras (ajuste sech², de la bitácora del 6 nov): 5 A 213,05 ± 1,86 fs; 6 A 152,26 ± 15,83; 7 A 151,01 ± 1,77;
  t0 170,8 / 14,4 / 164,1; P < 10⁻⁶.
- **No verificado:** `trabajo-practico/medicion/Medicion_6A_Autocorrelador.xlsx` cambió el 4 dic a las 17:35
  (sin commit), minutos antes de generar el informe; no se comprobó qué cambió ni si las cifras del informe
  coinciden con los libros actuales.
- No tiene aplicadas las reglas que el usuario fijó en el taller (ver sección 5, paso 2).
- Exposición final: `trabajo-practico/exposicion-final/Trabajo_Practico_Autocorrelador_Exposicion_Final.pptx`
  (4 dic). Asesoría: `trabajo-practico/asesoria-05-dic/Asesoria_Avance_Trabajo_Practico.pptx`.

**Git:** nada de esta tanda tiene commit ni push. Último commit: `b9f6500`.

## 3. Qué archivos se cambiaron y qué se tocó

Con commit: nada.

Sin commit (repo):
- `CLAUDE.md` — reparto entre agentes, fecha del taller, línea del informe final.
- `.claude/` — agentes `redactor-documentos` y `organizador-archivos`; skill `genera-contextualizacion`.
- `talleres/taller-01-fabrica-concentrado/` — todo el taller: `informe-taller.docx`, PDF de revisión v2–v15,
  `respuestas-comentarios-informe*.pdf` (rondas 1–3), `Resultados.xlsx` (38 corridas, solo lectura),
  `versiones/` (copias del docx antes de cada ronda), `resumen-caso.md`, `plan-experimental.*`,
  `seleccion-diseno.pdf`.
- `talleres/taller-01-fabrica-concentrado/codigo/analisis/` — `analisis_robusto.py`, `confirmacion.py`,
  `supuestos_taller.py`, `tablas_media_varianza.py`, `sorteo_confirmacion.py`, `figuras_informe_taller.py`,
  `figuras_revision_v2.py` y sus JSON de resultados.
- `talleres/taller-01-fabrica-concentrado/codigo/seleccion/matriz_seleccion_informe.py`;
  `codigo/respuestas/*_ronda3.py`.
- `trabajo-practico/informe-final/`, `trabajo-practico/exposicion-final/`, `trabajo-practico/asesoria-05-dic/`.
- `scripts/trabajo-practico/` — `analiza_medicion.py`, `generar_informe_final_docx.py`,
  `build_informe_final_docx.sh`, `verificar_informe_final_docx.py`, `docx_lib/`, renders de pptx.
- `trabajo-practico/medicion/Medicion_6A_Autocorrelador.xlsx` — modificado el 4 dic (contenido no revisado).
- `exposicion-tema-06/informe-caso/`, `scripts/tema-06/informe-caso/`, `notas/diseno-robusto/`,
  `scripts/diseno-robusto/` — de sesiones anteriores, sin commit.
- `handoff.md`, `handoffs/`, `notas/bitacora-sesiones.md`.

Fuera del repo:
- Memoria del agente: `conservar-ediciones-del-usuario-informe-taller.md`, `estilo-gutierrez-tema6.md`,
  `trabajo-practico-autocorrelador.md`.
- Los parches y copias intermedias del docx estaban en un directorio temporal de la sesión; no cuentan con que
  sigan existiendo.

## 4. Qué intentos fallaron

- **Regenerar el docx del taller con los scripts `generar_*`/`render_*` borra las ediciones manuales del
  usuario.** Método que sí funcionó: parchear `word/document.xml` dentro del zip con lxml y dejar el resto byte
  a byte; nunca abrir y guardar con LibreOffice ni python-docx. LibreOffice solo para convertir a PDF con
  `--outdir` en una carpeta temporal.
- Un agente redactor dejó el resultado en una carpeta temporal y no en el repo: los encargos deben decir
  «escribe el resultado sobre el archivo del repo», y el modelo principal comprueba el hash.
- Una ecuación se salía 19 pt del margen derecho: se partió en líneas. Los márgenes se miden con pymupdf sobre
  el PDF (área útil 113,4–555,3 pt).
- Las páginas del índice salen de LibreOffice; en Word hay que pulsar F9. Nunca se abrió en Word real.
- Métodos «adaptados» propios (t de la media de m corridas, curvatura con el MSE del modelo, columna z para
  dispersión) fueron rechazados por el usuario: solo fórmulas que estén en Montgomery o Gutiérrez–De la Vara,
  citadas con sección, ecuación y página.
- Citas mal atribuidas (p. ej. «dos pasos, nominal es lo mejor» puesto en Montgomery; es Gutiérrez–De la Vara
  p. 301, 302, 309): toda cita se comprueba contra las fichas de `notas/`.
- Restar cifras ya redondeadas dio 5,02 en vez de 5,01: calcular siempre con los valores completos.
- El 9 dic el usuario envió por error una consulta de otro proyecto (óptica no lineal) y pidió olvidarla: no
  dejó cambios en ningún repo.

## 5. Cuáles son los próximos pasos

1. **Informe final del trabajo práctico (12 dic).** Recalcular desde los tres libros de
   `trabajo-practico/medicion/` y comparar con `analisis_medicion.json` y con el docx; revisar qué cambió en
   `Medicion_6A_Autocorrelador.xlsx`.
2. Leer el docx completo contra las reglas del taller y proponer cambios al usuario antes de que lo revise en
   Word: primera persona («propia de nosotros», no «del equipo»), comillas “ ” y no « », nada de «optimizar»,
   solo métodos de la literatura con cita exacta, pruebas de supuestos ampliamente usadas, auditoría de
   referencias, resultados literales. Decidir con el usuario si se reordena a la estructura del curso
   (planteamiento, justificación del diseño, plan experimental, análisis, supuestos, conclusiones,
   recomendaciones). Desde que el usuario edite el docx, parchear y no regenerar.
3. **Exposición final (12 dic):** revisar que el pptx coincida con las cifras del informe una vez verificado.
4. Entregar en `.doc` (el curso pide doc); el índice se actualiza con F9 en Word.
5. Taller: preguntar al usuario si quiere dejar en el repo la versión que envió (sin la 4.9). Decisiones que
   quedaron abiertas y ya no urgen: estilo de citas, rótulo «AD» de la Figura 1, PDF de respuestas de la ronda 2.
6. Commit de toda la tanda cuando el usuario lo pida (repo público: sin datos personales de terceros ni PDF de
   `bibliografia/`).
