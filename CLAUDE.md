# Diseño de Experimentos

Proyecto de seguimiento de la materia **Diseño de Experimentos Avanzados (3008475)**,
Universidad Nacional de Colombia, semestre 2026-II. Profesora: Faviana Gutiérrez Rôa.

## Propósito

Seguir las temáticas, talleres y entregables de la materia. El usuario aporta bibliografía,
diapositivas con la teoría y software para los análisis. Las reglas completas del curso, el
calendario y la bibliografía están en `notas/generalidades-del-curso.md` — **leerlo antes de
preparar cualquier entregable**.

## Equipo y tema asignado

- Equipo: **Juan Esteban Rodríguez Ochoa** (usuario) y **Sebastián Zapata Henao**.
- Tema a exponer: **Tema 6 — Diseños Factoriales Fraccionados**, sábado **31 de octubre de 2026**.
- El repo es público y se usa para compartir avances con el compañero de equipo.

## Entregables del equipo (ver fechas exactas en las notas)

1. Exposición del tema 6 (ppt, 25%) — enviar 1 día antes (30 oct 2026).
2. Informe del caso del tema 6 (doc, ICONTEC, 20%) — el día de la exposición; el paper del
   caso se envía a los compañeros el miércoles previo (28 oct 2026).
3. Trabajo práctico de libre elección: exposición (ppt, 20%) + informe (doc, ICONTEC, 15%),
   12 dic 2026. Tema elegido el 26 sep, problema definido el 17 oct.
4. Taller (doc, 20%) — se recibió el 21 nov; según el correo de la profesora se entrega hasta la medianoche del
   lunes 7 dic 2026 (individual o en pareja). Caso «Fábrica de Concentrado para Animales»: resumen en
   `talleres/taller-01-fabrica-concentrado/resumen-caso.md`.

Todo se envía a doe_unal@yahoo.com. Retraso: −10 % por día, máximo 3 retrasos.

## Reparto del trabajo entre agentes (desde el 25 nov 2026)

- **Modelo principal (Opus): solo piensa.** Analiza los problemas, decide método y diseño, interpreta resultados,
  redacta encargos precisos y revisa lo que devuelven los agentes. No escribe documentos ni mueve archivos.
- **`redactor-documentos` (Sonnet):** lee y escribe documentos. Definición en `.claude/agents/redactor-documentos.md`.
- **`organizador-archivos` (Haiku):** mueve, copia y renombra archivos dentro del repo, sin borrar ni editar.
  Definición en `.claude/agents/organizador-archivos.md`.
- Los agentes no ven la conversación: cada encargo lleva objetivo, rutas, decisiones ya tomadas, cifras literales y
  formato de salida. Antes de dar algo por hecho, el modelo principal comprueba el archivo resultante.
- No lanzar los dos a la vez sobre los mismos archivos: primero se mueve, después se corrigen las referencias.

## Convenciones

- Idioma de notas, README y commits: español.
- Cada taller va en `talleres/taller-NN-<tema>/` con su enunciado, datos, código y solución.
- Los datos crudos van en `datos/`; no se modifican, se procesan desde `scripts/` o el taller.
- Bibliografía y diapositivas se guardan tal cual se reciben (PDF, PPTX, etc.). Los PDF de
  `bibliografia/` están ignorados por git (libros con derechos de autor; el repo es público).
- El trabajo práctico se documenta en `trabajo-practico/bitacora-trabajo-practico.docx`
  (Parte I bitácora, Parte II borrador del informe). Es binario: no editarlo en paralelo.
- **Informe final del trabajo práctico**: `trabajo-practico/informe-final/` (PDF ICONTEC + JSON del análisis); se
  regenera con `scripts/trabajo-practico/build_informe_final.sh` (analiza_medicion.py → render_informe_final.py →
  Chrome en dos pasadas → paginas_informe.py). Los libros de medición están en `trabajo-practico/medicion/`.
- Lo que se lea del tema 6 se acumula en `notas/tema-06-factoriales-fraccionados.md`
  (con fuente y página) para construir la exposición y el informe del caso.
- Al cerrar cada sesión, registrar lo hecho y lo pendiente en `notas/bitacora-sesiones.md`.
- **Handoffs:** con la orden «Genera contextualizacion» se usa la skill `.claude/skills/genera-contextualizacion/`:
  escribe `handoffs/handoff-AAAA-MM-DD.md` (objetivo, estado, archivos, intentos fallidos, próximos pasos) y copia el
  más reciente a `handoff.md` en la raíz. Un agente nuevo debe leer `handoff.md` antes de empezar.
- Antes de resolver un taller o preparar la exposición, consultar las diapositivas y la
  bibliografía del tema; para el tema 6, priorizar Montgomery y Gutiérrez–De la Vara.
- **Montgomery ya está leído y resumido** en `notas/montgomery/` (una ficha técnica por
  capítulo; índice en `notas/montgomery/README.md`). Consultar la ficha del capítulo que
  haga falta en lugar de volver a leer el libro; el PDF es un escaneo sin texto y no está en
  el repo. El tema 6 corresponde a `cap-08-factoriales-fraccionados-2k-p.md`.
- **Gutiérrez–De la Vara** se resume igual en `notas/gutierrez-de-la-vara/` (caps. 2 y 8;
  el PDF local sí tiene capa de texto). La teoría del diseño de comparación simple (cap. 2 de ambos
  libros) se ensambla en PDF con `scripts/trabajo-practico/build_teoria.sh`.
- **Las diapositivas de la profesora** están transcritas en `notas/clases/` (una nota por tema,
  con una sección final "Estructura didáctica de la profesora"). Las exposiciones del equipo
  siguen esa estructura: títulos en forma de pregunta, hipótesis como H0/HA, tablas ANOVA con
  columnas SV, SS, DF, MS, F0, P-Value, supuestos con prueba gráfica y analítica, y Minitab.
- **Exposición del tema 6**: presentación y guía de estudio en `exposicion-tema-06/`; se
  regeneran desde `scripts/tema-06/` con `./build.sh` (fraccionados 2^(k−p), contenido en
  `contenido.py`) y `./build.sh 3k` (diseños 3^k y niveles mixtos, cap. 9, contenido en
  `contenido_3k.py`) y `./build.sh combinado` (copia de los fraccionados que combina Montgomery con
  Gutiérrez–De la Vara, contenido en `contenido_combinado.py`; ver abajo). Los bloques comunes están en
  `bloques.py`; los cálculos en `doe.py` y `doe3.py`.
  Son dos presentaciones separadas mientras se editan; se unirán cuando ambas estén listas.
- **Estilo de la exposición del tema 6 (desde el 30 oct 2026):** Juan Esteban quiere simplificar la
  presentación de fraccionados con el estilo «más sencillo» del cap. 8 de Gutiérrez–De la Vara. Antes de
  editar `scripts/tema-06/contenido.py`, leer la sección 1 (estilo) y la sección 3 (diferencias con
  Montgomery) de `notas/gutierrez-de-la-vara/cap-08-factoriales-fraccionados-2k-p.md`, y esperar sus
  indicaciones concretas antes de reestructurar.
  Desde el 30 oct 2026 existe una versión aparte, `contenido_combinado.py` → `Tema6_Fraccionados_Montgomery_Gutierrez.pptx`
  (115 diapositivas): orden y explicaciones de Gutiérrez, terminología y temas extra de Montgomery, ejemplos de
  ambos. Las ediciones de estilo Gutiérrez van ahí; `contenido.py` queda como la versión solo Montgomery.
- **Desde el 30 oct 2026 (noche) la presentación combinada se edita a mano en PowerPoint** (Juan Esteban borró
  diapositivas). **No regenerarla con `./build.sh combinado`**: pisaría sus ediciones. Lo nuevo se escribe en
  `contenido_combinado.py`, se genera aparte solo lo nuevo y se inserta con
  `scripts/tema-06/insertar_diapositivas.py` (ubica por el título de la diapositiva anterior). Los números de
  diapositiva que él cite son los de su archivo. No escribir el .pptx mientras PowerPoint lo tenga abierto con
  cambios sin guardar.
- Los informes siguen Normas ICONTEC y deben incluir siempre: planteamiento del problema,
  justificación del diseño, plan experimental, análisis e interpretación, validación de
  supuestos, conclusiones y recomendaciones.
- Los resultados de análisis se reportan de forma literal (tablas ANOVA, p-valores, efectos),
  no resumidos.
- **Nunca subir al repo datos personales de terceros** (la lista de equipos con cédulas y
  correos, `notas/DOE - Equipos*.pdf`, está ignorada por git y se conserva solo localmente).
