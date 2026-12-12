# Bitácora de sesiones de trabajo

Registro de cada sesión de trabajo en el repositorio: qué se hizo, qué decisiones se tomaron y
qué queda pendiente. La entrada más reciente va arriba.

## 2026-12-11 (tarde) — Informe final, ronda 3: supuestos sobre residuos, potencia y revisión de citas

### Hecho
- El usuario respondió las 18 respuestas del PDF de comentarios con decisiones; se aplicaron en
  `scripts/trabajo-practico/render_informe_final.py`, se regeneró el PDF (49 páginas, 25 figuras, 25 tablas) y se
  trasplantaron al DOCX solo los bloques cambiados (57); texto e imágenes del DOCX coinciden con el de referencia.
  Respaldos `…_2026-12-11a.pdf` y `…_2026-12-11a.docx` en `trabajo-practico/informe-final/versiones/`.
- Salió el coeficiente de variación de todo el informe: la dispersión se reporta con S y con el error estándar de la
  media (0,62 / 0,55 / 0,59 fs con sech²).
- Los supuestos se verifican sobre los residuos (cada ancho menos la media de su corriente), por corriente: gráfica de
  residuos contra el orden y Durbin-Watson; gráfica de probabilidad normal de los residuos, Shapiro-Wilk y
  Anderson-Darling. Los valores numéricos no cambian (restar la media no altera las pruebas). En `figuras_informe.py`,
  `fig_orden` y `fig_normal` ahora grafican residuos.
- Salió la sección de análisis de sensibilidad (FWHM × 0,65 y tabla); la prueba de Wilcoxon se conserva dentro de la
  sección de normalidad como respaldo de 5 A (W = 0, P = 0,0039). La sensibilidad de ±300 fs² por espejo del capítulo 5
  se dejó (está en una frase que el usuario escribió): pendiente de que confirme.
- Salió la sección del ANOVA con Levene y Bartlett, y sus llamadas del anexo B.
- Sección de potencia reescrita (ahora 3.5): con δ = 10 fs y la S del piloto (4,58 fs) la potencia con n = 9 es
  0,9999; con la σ conservadora (7,13 fs), 0,956; con la S observada, 1,000. Potencia 0,90 exige δ/S = 1,24: σ de
  8,1 fs para δ = 10 fs, o una diferencia mínima detectable de 2,0 a 2,3 fs (sech²) y 2,3 a 2,6 fs (gaussiana).
- Sección 4.2 y conclusión 7: se quitó el cálculo de plausibilidad del efecto del día; queda que el día podría ser un
  factor significativo (alimentación eléctrica, clima) y que no se puede estimar. El piloto solo se usa como fuente de
  la desviación estándar.
- Se quitó toda mención de reproducibilidad salvo la recomendación 3 (estudio futuro) y la limitación del barrido a
  5 A (1,8 anchos).
- Glosario: entradas nuevas de error estándar de la media, repetibilidad, residuo y TOD; la sección 5.3 explica la
  importancia del TOD y la tabla de materiales trae su columna.
- Error corregido en la sección 1.1: decía que un pulso sech² de 54 fs necesita 8,6 nm; son 11,8 nm. Con los 8,5 nm de
  la tabla 4 de la hoja de fábrica el límite sech² es de unos 75 fs, compatible con los 70 fs de la tabla 4 y no con
  los 54 fs de la tabla 5; se añadió una frase con esa salvedad en 4.3.3.
- Revisión de citas contra las fuentes (agente, con los PDF locales y la web): 11 de 17 atribuciones correctas; se
  corrigieron en el texto: calibración del eje (Diels y Rudolph fig. 9.6 = lámina de vidrio; Donnelly y Grossman =
  conteo de franjas; se quitó “desplazar el brazo”), tabla de factores de deconvolución (solo Sala 1980, tabla II; la
  tabla 9.1 de Diels solo trae gaussiana y sech²), cristal grueso (Diels p. 468 para el ancho de banda; Weiner 1983
  dice que el ancho aparente puede ser mayor o menor), relaciones 3:1 y 8:1 (sec. 9.2), ecs. 1.125 y 1.127, ecs. 5.1 a
  5.5, Franken solo para la primera observación y la fórmula a Boyd (cap. 2), y las curvas OC de Montgomery 2-4.2 son
  de dos medias. Los datos de páginas de Diels (652), Gutiérrez (545) y Montgomery (686) quedaron confirmados con los
  PDF.
- Presentación (`render_exposicion_final_pptx.py`): 34 diapositivas. Salió la del ANOVA; la de sensibilidad pasó a ser
  la del respaldo con Wilcoxon (23); residuos en las de supuestos; EE en lugar de CV; potencia, día, limitaciones,
  conclusiones y recomendaciones como en el informe. Respaldo `versiones/…_2026-12-11a.pptx`.

### Pendiente
- **Animación en Blender de la autocorrelación (a medias, pausada por el usuario el 11 dic por la noche).** Guion en
  `scripts/trabajo-practico/blender_autocorrelacion.py` (Blender 5.2 de Windows, en segundo plano; 996 fotogramas a
  24 fps, 21 posiciones del micrómetro). La prueba de tres fotogramas renderizó sin errores en
  `C:\Users\Public\autocorr-blender\` (prueba_0020, 0477 y 0960), pero **aún no se han mirado las imágenes**. Falta:
  revisar la composición, renderizar todo, codificar a MP4 (no hay ffmpeg en WSL; instalar `imageio-ffmpeg` en la
  venv), guardar el vídeo y el .blend en `trabajo-practico/exposicion-final/animacion/` e insertarlo en una
  diapositiva nueva de la presentación.
- Ronda 4 del informe (11 dic, noche), ya aplicada y sin registrar arriba: fecha de portada 12 dic 2026, frase de la
  lente, sección 1.6 (factores no controlados), 9 % frente a 11–12 %, n = 8 frente a 9, se quitó el FWHM × 0,65 de
  las tablas 5 y 7, “d observado” del anexo C, frase sobre la decisión y el día en 4.2 y conclusión 7; el usuario
  borró el párrafo “Archivos” del anexo B y se respetó. Respaldos `…_2026-12-11b`.
- Abrir el DOCX en Word y actualizar contenido y listas con F9.
- Confirmar con el usuario: sensibilidad ±300 fs² del capítulo 5 (se dejó) y la frase nueva de 4.3.3 sobre el espectro
  de 8,5 nm.
- Sin comprobar en la fuente: fórmula con sinc² en Boyd (2020) y las fórmulas del valor P de Anderson-Darling en
  D'Agostino y Stephens (1986); Birch y Downs (1993) tiene una corrección de 1994 sin citar.
- `trabajo-practico/informe-final/respuestas-comentarios-informe-final.pdf` describe el informe de la ronda 2 (aún
  habla de CV, ANOVA y sensibilidad): no se actualizó.
- `trabajo-practico/dispersion/estimacion-dispersion.md` sigue desactualizado.
- Nada del 11 dic tiene commit (no se ha pedido).
- Entrega del 12 dic: informe (doc) y presentación (ppt) a doe_unal@yahoo.com.

## 2026-12-10/11 — Comentarios del informe final (rondas 1 y 2), fecha de 7 A y presentación

### Hecho
- 10 dic: primera ronda de comentarios de Word del informe final aplicada; la lectura del “factor 2” se cambió por
  “la razón medido/fábrica no es constante (1,99 / 2,07 / 2,80): ensanchamiento que depende del pulso, no error de
  escala del eje”, en el informe y en la presentación; la sesión de 7 A quedó como jueves 29 de octubre de 2026 en
  informe y presentación (el libro `Medicion_7A_Autocorrelador.xlsx` aún dice “sábado 31 oct” en la hoja Registro:
  dato crudo, no se tocó). Commit `8350e56` y push; el `.gitignore` ahora ignora `~$*`.
- 11 dic: segunda ronda, 36 comentarios (18 de cambio y 18 de pregunta “No escrito”) más dos ediciones de texto del
  usuario, que se conservaron (frase de la limitación de dispersión y título “Recomendaciones y futuros pasos”).
- Cambios aplicados en `scripts/trabajo-practico/render_informe_final.py`: se eliminó la hoja de fábrica
  “reinterpretada” (τ0,G) de todo el informe, los valores de fábrica quedan fijos en 107, 76 y 54 fs para las dos
  formas; se quitaron las menciones de Minitab y las salidas de la prueba t ahora son de Python
  (scipy.stats.ttest_1samp), con un listado de las llamadas en el anexo B; se quitó la sección 3.8 (comparación con el
  piloto) y lo que dependía de ella (15 fs entre sesiones, “5,6 a 7,2 veces”); se quitó la figura de residuos; se
  agregó la sección 1.3.2 “Cómo se calcula el GDD de un montaje”; el capítulo 5 se simplificó (sin TOD ni GVM en el
  cuerpo) y se redujeron columnas en las tablas de todo el informe; limitaciones y recomendaciones según los
  comentarios (la recomendación final es un diseño robusto en lugar de un factorial).
- Dispersión (`scripts/trabajo-practico/estima_dispersion.py`, JSON regenerado): el aire ya no se cuenta (≈ 22 fs² por
  metro, despreciable) y la forma gaussiana entra con el mismo ancho de fábrica. GDD de referencia 1469 fs² por brazo;
  explica 11 / 23 / 31 % (sech²) y 5 / 17 / 34 % (gaussiana) a 5 / 6 / 7 A.
- Resultado: PDF de 50 páginas, 25 figuras y 26 tablas. El DOCX del usuario no se regeneró: se trasplantaron por
  bloques solo los párrafos, tablas y figuras que cambiaron frente a un DOCX de referencia, y se quitaron los
  comentarios; el texto coincide con el de referencia. Respaldos en `trabajo-practico/informe-final/versiones/`
  (`…_comentarios_2026-12-11.docx`, `…_2026-12-10.pdf`).
- Respuestas a las 18 preguntas: `trabajo-practico/informe-final/respuestas-comentarios-informe-final.pdf`
  (10 páginas), generado con `scripts/trabajo-practico/build_respuestas_comentarios_informe.sh`.
- Bibliografía: 25 referencias, todas citadas en el texto; salió Malitson (1965) porque la sílice ya no entra en el
  cálculo y entró D'Agostino y Stephens (1986), que el anexo B citaba sin entrada. Un agente verificó con Crossref y
  catálogos que todas existen; los 14 artículos coinciden exactamente.
- Presentación (`render_exposicion_final_pptx.py`, 35 diapositivas) actualizada con los mismos cambios: diapositivas
  5, 16, 22, 25, 28, 29, 31, 32, 33 y 34 y sus notas. Respaldo `versiones/…_2026-12-10.pptx`.

### Pendiente
- Abrir el DOCX en Word y actualizar contenido y listas con F9.
- `trabajo-practico/dispersion/estimacion-dispersion.md` quedó desactualizado (todavía cuenta 1 m de aire y la
  gaussiana reinterpretada).
- Datos menores de la bibliografía sin comprobar: número de páginas de Gutiérrez–De la Vara (545 p.) y de Diels y
  Rudolph (652 frente a 680 de la editorial), y la hoja de datos Carmel X-780 Rev. E de Calmar, que no se localizó en
  línea.
- Confirmar con el cuaderno la lectura de 7 A R07 a 90 µm (9,798e-6).
- Entrega del 12 dic: informe (doc) y presentación (ppt) a doe_unal@yahoo.com.

## 2026-12-09/10 — Ajuste gaussiano y dispersión en el informe final y la presentación; revisión de cifras

### Hecho
- Informe final (`trabajo-practico/informe-final/`, generado desde `scripts/trabajo-practico/render_informe_final.py` con
  `build_informe_final.sh` y `build_informe_final_docx.sh --forzar`): el PDF pasa de 45 a 49 páginas y el DOCX se
  regeneró; el verificador termina en “TODO OK” con 1 aviso. En el capítulo 3, el ajuste gaussiano se reporta al mismo
  nivel que el sech²: descriptivos, normalidad y prueba t por corriente. Medias gaussianas: 237,15 / 175,69 / 169,34 fs.
  Usamos dos referencias para el gaussiano: (a) la hoja tal cual, 107/76/54 fs, con t0 = 192,27 / 163,15 / 167,46;
  (b) la reinterpretada τ0,G = τ0·0,7071/0,65 = 116,4 / 82,7 / 58,7 fs, con t0 = 178,38 / 152,23 / 160,57. Se rechaza H0
  en todas y el IC queda fuera de ±10 fs. El sech² sigue siendo la forma de referencia para decidir.
- Capítulo nuevo “5. Estimaciones adicionales: dispersión en el autocorrelador”. Presupuesto de GDD por brazo: 1491 fs²
  (cubo BS014 1183, lente supuesta LA1131-B 247, medio BBO 39, 1 m de aire 22; espejos supuestos sin dispersión). La
  dispersión explica el 11 / 23 / 32 % del ensanche con sech² y el 4 / 15 / 30 % con gaussiano. Con +300 fs² por espejo
  llega al 53–56 % a 7 A. El problema inverso pide 8270 / 4445 / 3464 fs². También actualizamos el resumen, el abstract,
  la sección 4.3.2, las conclusiones, las recomendaciones y la bibliografía (7 referencias nuevas, entre ellas Malitson
  1965 y Eimerl et al. 1987).
- Presentación (`trabajo-practico/exposicion-final/`, desde `render_exposicion_final_pptx.py`): pasa de 32 a 35
  diapositivas. La 22 es la prueba gaussiana; la 29 y la 30, el presupuesto de GDD y su figura; ajustamos la 18, 20, 23,
  27, 33 y 34.
- Respaldos de las versiones del 4 dic en las carpetas `versiones/`.
- Revisión de cifras (10 dic). La hoja de 6 A tiene corregida la lectura de R03 en 130 µm (2,66 × 10⁻⁵ W; antes
  2,66 × 10⁻⁶), y es el único dato crudo que cambió frente al commit. El análisis rehecho sobre las tres hojas da un
  JSON idéntico al usado. Coinciden: las 594 lecturas del Anexo A, las 27 filas de la Tabla 7, el DOCX con el PDF y las
  cifras de las diapositivas 18–28 y 33. No queda ninguna cifra del 6 A sin corregir (152,26 fs). Medias sech²:
  213,05 / 157,38 / 151,01 fs.

### Pendiente
- Confirmar con el cuaderno la lectura de 7 A, R07, 90 µm: 9,798 × 10⁻⁶ W (sospecha de 6,798; si lo fuera, la media de
  7 A pasaría de 151,01 a 150,59 fs, sin cambiar la decisión). La de 7 A, R04, 70 µm (8,64413 × 10⁻⁸) está copiada con
  más cifras.
- 6 A, R09: la hora de fin es igual a la de inicio (07:57); el informe ya lo declara.
- Confirmar los supuestos: qué espejo es cada referencia, la lente real, las distancias en aire y si el pulso de fábrica
  sale con chirp; posible correo a Thorlabs pidiendo el GDD de los recubrimientos E03 y P01.
- Confirmar las referencias Malitson y Eimerl. Faltan en la bibliografía las entradas de Schott (N-BK7) y de la
  ecuación del aire, que se citan en la sección 5.3.
- Revisar el texto antiguo con las reglas de estilo del taller (queda un « » y una forma de la raíz de la palabra
  vetada), pasar a .doc, actualizar el índice con F9 en Word y abrir el pptx en PowerPoint.
- Entrega el sábado 12 dic 2026 a doe_unal@yahoo.com. No hay commit todavía.

## 2026-12-09 (miércoles, tarde) — Estimación de la dispersión del autocorrelador

### Hecho
- Estimación por cálculo (no medición) del GDD que acumula el pulso en cada brazo del autocorrelador y del ancho que
  estaría midiendo el montaje: nota `trabajo-practico/dispersion/estimacion-dispersion.md`, a partir de
  `trabajo-practico/dispersion/estimacion_dispersion.json` (generado por `scripts/trabajo-practico/estima_dispersion.py`).
- Resultado: el vidrio del cubo BS014 aporta ≈ 1183 fs² por paso y domina; con un paso por el cubo un pulso de 54 fs
  llega al cristal con ≈ 94 fs, y con dos pasos con ≈ 134 fs. Aun así la razón medido/estimado queda entre 1,24 y
  2,22 en los seis escenarios; harían falta ≈ 8270, 4445 y 3464 fs² (5, 6 y 7 A). La dispersión no explica por sí
  sola lo medido.
- Los espejos BB1-E03 y PF10-03-P01 no tienen GDD publicado por Thorlabs; entran como escenarios (supuestos).
- Geometría de un paso por el cubo confirmada por Juan Esteban (9 dic); los escenarios de dos pasos (C y D) quedan
  rotulados como descartados. Se agregó a la nota la sección 7 (comparación sech² frente a gaussiana, un solo paso).
- El JSON se regeneró con el medido de 6 A en 157,38 fs (antes 152,26); se actualizaron tablas y problema inverso.
- Lente de enfoque supuesta: Thorlabs LA1131-B (N-BK7, Ø 1", f = 50 mm, 5,3 mm de espesor central); aporta 247 fs² y el
  total por brazo pasa de 1244 a 1491 fs² (caso de referencia de la nota, sección 7). Alternativas LA1608-B y LA1509-B
  cambian el resultado menos de 3 fs.

### Pendiente
- Juan Esteban debe confirmar qué referencia es cada espejo, el
  ángulo y la polarización en los espejos, la lente y otros vidrios (material y espesor), las distancias en aire y
  si el láser tiene pre-chirp.
- Verificar en las fuentes originales los dos datos marcados como no verificados en la nota (GDD de la plata
  ultrafast-enhanced y longitudes de interacción recomendadas por EKSMA).
- Comprobar qué valor de 6 A trae el docx del informe final (152,26 frente a 157,38).
- Confirmar cuál es la lente real del montaje (la LA1131-B es un supuesto).
- Sin commit (no se ha pedido).

## 2026-12-09 (miércoles) — Cierre del taller y estado del informe final

### Hecho
- Entre el 25 nov y el 7 dic se resolvió el taller «Fábrica de Concentrado para Animales»
  (`talleres/taller-01-fabrica-concentrado/`): diseño 2^(6−1) de 32 corridas, 2 corridas de prueba previa y 6 de
  confirmación (33–38), informe en Word con cinco rondas de comentarios de Juan Esteban hasta la versión v15
  (`informe-taller.docx`, `informe-taller-v15-revision.pdf`). Juan Esteban informó el 8 dic que lo entregó.
- Modelo reducido (A, D, E, T, AD): MSE 82,06 con 26 gl; S 9,06; R² 97,17 %. Mejor combinación = condiciones
  actuales (48,3 % dentro de 460 ± 20). Confirmación: las seis corridas caen en sus intervalos de predicción;
  curvatura F0 3,55, P 0,200. Supuestos: Shapiro-Wilk P 0,880; Levene y Bartlett P mínimos 0,117 y 0,126;
  Durbin-Watson d 2,48.
- Reglas de redacción que fijó Juan Esteban para los informes: conservar sus ediciones manuales del Word
  (parchear, no regenerar), primera persona, comillas “ ”, no hablar de «optimizar», solo métodos y fórmulas de
  la literatura con cita exacta.
- 8 dic: se confirmó que el informe final del trabajo práctico ya existe
  (`trabajo-practico/informe-final/Informe_Final_Trabajo_Practico_Autocorrelador.docx` y `.pdf`, 45 págs., 4 dic),
  con el mismo formato de página que el taller pero con estructura de informe técnico (marco teórico,
  metodología, resultados, discusión).
- Handoff: `handoffs/handoff-2026-12-09.md` (copiado a `handoff.md`).

### Pendiente
- La orden «Elimina la sección 4.9 completa» no se aplicó en el docx del repo; no se sabe qué versión se envió.
- Informe final y exposición del trabajo práctico (12 dic): recalcular desde los libros de medición
  (`Medicion_6A_Autocorrelador.xlsx` cambió el 4 dic, sin revisar), aplicar las reglas de redacción del taller y
  revisar el pptx contra el informe.
- Nada de esta tanda tiene commit (no se ha pedido).

## 2026-11-07 (sábado) — Lectura a fondo del paper del robot Fanuc

### Hecho
- Se releyó completo Şirinterlikçi et al. (2009) (`exposicion-tema-06/TechnologyInterface-…pdf`), con las
  ecuaciones revisadas en imagen. Se recalcularon los p-valores de las tablas 4 y 5 y se confirmaron los generadores
  y la errata «SC = PW = MD» → SD = PW = MI.
- Duda de Juan Esteban: qué son las 35 «corridas» si el paper dice que no hay réplicas. Respuesta: son 16 corridas
  (2^(6−2)) y en cada una el robot va 35 veces al punto; las 35 lecturas se resumen en un AP y un RP por corrida, son
  submuestras y no réplicas. Se agregó a `notas/tema-06-factoriales-fraccionados.md` junto con otras erratas.
- Commit de los cambios pendientes de la sesión del 30–31 oct (presentación combinada, `insertar_diapositivas.py`).

### Pendiente
- Los pendientes del 30 oct siguen abiertos (revisar rayas de Lenth y diapositivas de 4 bloques en PowerPoint).
## 2026-11-06 (viernes, tarde) — Informe final del trabajo práctico

### Hecho
- Juan Esteban informó que las mediciones están completas (27 trazas: 9 por corriente, 27/28/31 oct) y pidió el
  informe completo en PDF: introducción, marco teórico con gráficas y esquemas, metodología, resultados, discusión
  desde el DOE, conclusiones y abstract. Generado `trabajo-practico/informe-final/Informe_Final_Trabajo_Practico_Autocorrelador.pdf`
  (45 págs., estructura ICONTEC: portada, resumen/abstract con palabras clave, contenido y listas numerados,
  glosario, introducción, 4 capítulos, conclusiones, recomendaciones, bibliografía ICONTEC, anexos con datos crudos).
- Scripts nuevos en `scripts/trabajo-practico/`: `analiza_medicion.py` (lee los tres libros; FWHM del Excel, ajuste
  sech² y gaussiano por traza, t de una muestra, Shapiro, Anderson-Darling, Durbin-Watson, potencia, Levene/Bartlett/ANOVA
  descriptivos → `informe-final/analisis_medicion.json`), `figuras_informe.py` (esquema del autocorrelador, principio,
  flujo, plan balanceado vs ejecutado, 27 trazas, puntos, orden, normalidad, residuos, piloto, GDD, curva de potencia,
  tabla 5 de fábrica), `render_informe_final.py` (HTML + KaTeX), `paginas_informe.py` (números de página del
  contenido en dos pasadas y folio con pymupdf) y `build_informe_final.sh` (Chrome headless, ~1,5 min).
- Resultados (ajuste sech²): 5 A 213,05 ± 1,86 fs (τ0 107); 6 A 152,26 ± 15,83 (τ0 76); 7 A 151,01 ± 1,77 (τ0 54).
  t0 = 170,8 / 14,4 / 164,1; P < 10⁻⁶; IC de la diferencia muy fuera de ±10 fs → «desviación» en los tres. Razones
  1,99 / 2,00 / 2,80. Robusto a FWHM×0,65, gaussiano, Wilcoxon y sin R03.
- Hallazgos que el informe declara: (1) R03 de 6 A tiene la lectura de 130 µm diez veces baja (2,66e-6 en vez de
  ≈2,7e-5; error de lectura/transcripción); se conserva por la regla del protocolo y se da el análisis sin ella.
  (2) Razón ≈ 2,00 exacta en 5 y 6 A: compatible con un error del factor 2 de τ = 2Δx/c (nunca se verificó el brazo);
  con factor 1 saldrían 106,5 y 76,1 fs (no se rechazaría H0) y 75,5 a 7 A (frente a 70 de la tabla 4). Es la
  recomendación principal. (3) El día quedó confundido con la corriente; el piloto a 5 A (198,4) frente a la definitiva
  (213,1) muestra ≈15 fs entre sesiones (Welch P = 0,001). (4) Encendido, temperatura y potencia no se anotaron.
- Revisado visualmente (pymupdf): corregidos rótulos del esquema, tablas que se partían y la figura de fábrica.

### Pendiente
- Que Juan Esteban y Sebastián lean el informe; falta la exposición del trabajo práctico (ppt, 12 dic) y revisar si
  la profesora exige Minitab literal (las salidas se imprimen en formato Minitab pero se calcularon con scipy).
- Sin commit (no se ha pedido).

## 2026-11-06 (viernes) — Datos de la medición a 5 A

### Hecho
- Se subió `trabajo-practico/medicion/Medicion_5A_Autocorrelador.xlsx` con las 9 réplicas medidas el martes
  27 oct (R01–R09, 22 posiciones cada una; corridas de 7:03 a 8:27, todas marcadas como válidas). No hubo
  reposiciones (R10–R12 vacías).

- Se subieron también los libros de 6 A (miércoles 28 oct, 6:40 a 7:57) y 7 A (sábado 31 oct, 5:19 a 6:43),
  cada uno con sus 9 réplicas completas (22 posiciones), todas válidas y sin reposiciones.
- Ojo: en 6 A la R09 tiene hora de inicio y de fin iguales (07:57), así que su duración sale 0 min;
  probablemente la hora de fin está mal escrita. Corregirla antes de reportar tiempos por corrida.

### Pendiente
- Corregir la hora de fin de la R09 a 6 A.
- Análisis de las tres corrientes: ajuste sech², prueba t contra τ0 y declarar en el informe que el día
  quedó confundido con la corriente.

## 2026-10-30 (viernes, noche) — Proyección, doblez y rayas de Lenth en el Pareto

### Hecho
- Juan Esteban preguntó por la proyección cuando los factores activos forman una palabra. Se explicó con
  el ejemplo del ojo (2^(7−4), ABD palabra → dos réplicas de un 2^(3−1)) y el paso siguiente en dos
  variantes, con los datos de Montgomery recalculados. Completar las cuatro esquinas que faltan en A, B y D
  da A = 1.21, B = 37.24, D = 28.04 y BD = 19.41. El bloque queda confundido con ABD. El doblez completo da
  los valores de la tabla del ejemplo 8-7. Las 8 corridas del doblez caen justo en las 4 esquinas que faltaban.
- Hallazgo: las diapositivas no muestran la tabla de la segunda fracción del doblez ni el cálculo de ℓ′.
  Completar las esquinas faltantes no está desarrollado en ninguno de los dos libros.
- Diapositiva 50 (ejemplo 3, moldeo): el Pareto ahora trae la raya continua del ME = 2.41 y la punteada del
  SME = 4.89 de Lenth. Las notas explican el cálculo paso a paso (s0, PSE = 0.9375, t = 2.571 y 5.219) y cómo
  se leen las dos rayas. `bars()` acepta `refs` y los dos renderizadores las dibujan.
- Después, a pedido de Juan Esteban, se agregaron las rayas ME y SME a todos los Pareto de la presentación
  combinada (diapositivas 30, 32, 50, 94, 100 y 106), con un párrafo de lectura en cada una. Semiconductores
  (las dos mitades) y el ojo: los activos superan las dos rayas. Vibración (7 efectos, 3 activos): ME = 18.91 y
  SME = 45.27, solo E supera el ME. Plackett-Burman: ME = 54.70 y SME = 117.17, ningún efecto lo supera. Las dos
  ilustran la advertencia de Montgomery: Lenth falla con muchos efectos activos. El Pareto del ojo pasó a
  valores absolutos. La diapositiva de Lenth de la sección 7 ahora define también el SME.
- Bajo cada tabla ANOVA se agregó el resumen del modelo al estilo de Minitab, con S, R² y R² ajustado
  (diapositivas 27, 31, 51, 88 y 95). La diapositiva genérica de la tabla ANOVA trae las fórmulas y cuándo usar
  el R² ajustado. Para la CNC (tabla 8-18 del libro) se calculó con la convención de Minitab, que cuenta los
  bloques en el modelo: R² = 84.47 % y R² ajustado = 79.94 %. La vibración da 93.71 %, igual que Gutiérrez.
- Diapositiva 55 (cómo se escogen los generadores): el paso 8 decía «sin poner en la misma cadena los que
  pueden interactuar», que es impreciso porque en las cadenas van interacciones y no factores. Ahora dice que
  dos interacciones sospechosas no deben caer en la misma cadena, con la regla de Montgomery: los factores
  que pueden interactuar van en el diseño básico. Las notas traen un ejemplo de asignación buena y mala en el
  2^(6−2) con E = ABC y F = BCD.
- Diapositiva 56 (aberración mínima) reescrita con la terminología de Gutiérrez, cap. 8, pág. 280, cotejada
  en el PDF: relación definidora, patrón de longitud de palabra W = (A1, …, Ak), pares de interacciones dobles
  que son alias, d_MA y criterio A_r, glosario de «mínima aberración». Los diseños son d1 y d2 de su ec. 8.3,
  más d3, que es el diseño A de Montgomery. Pares de alias recalculados: 3, 6 y 9. Las notas explican la
  correspondencia con Montgomery: d2 es su diseño B, y su diseño C es d1 con las letras cambiadas.
- **Cambio de flujo:** Juan Esteban borró diapositivas a mano en PowerPoint. Su versión tiene 101, contra 115 de la
  generada. Desde ahora esa presentación no se regenera. Ver CLAUDE.md y `scripts/tema-06/insertar_diapositivas.py`.
- Pidió un ejemplo de 4 bloques para la diapositiva 66 de su versión («¿Cómo se separa un fraccionado en bloques?»).
  Se escribieron dos diapositivas en `contenido_combinado.py` con el mismo moldeo en 4 turnos de 4 corridas:
  «¿Y si hacen falta 4 bloques? Dos columnas y su producto» y «¿Qué pasa con los efectos con 4 bloques?». Se
  confunden ABD, ABF y su producto DF. En el 2^(6−2) ese producto cae en la cadena de dobles AE = BC = DF, por eso
  Montgomery recomienda 2 bloques de 8. Con corrimientos 0, 4, 2 y 10 solo cambian las tres cadenas confundidas,
  en 4, 6 y 2 unidades. Generadas aparte y probadas sobre una copia de su autorrecuperación.
- 31 oct, madrugada. Diapositiva 83 (vibración): se recalculó Lenth de forma independiente y está bien: PSE = 5.025,
  ME = 18.91 y SME = 45.27. E supera el ME, y C y A no. Lenth falla porque 3 de 7 efectos son activos y d = 2.33. Con el
  error del mejor ANOVA, el umbral es 2.776 × √(16.535/2) = 7.98, que superan A, C y E. No se cambió la diapositiva.
- 31 oct, sección 9 (resolución IV y V) rehecha con tres ideas de Montgomery, a pedido de Juan Esteban. Se reemplazaron
  sus diapositivas 97 a 99 (diseños mínimos, fracciones irregulares, doblez parcial) por cuatro: por qué el doblez
  completo convierte III en IV (palabras impares cambian de signo y desaparecen, con el 2^(7−4)); paso a paso del
  2^(3−1) al 2^(4−1) (tabla 8-27); el doblez de IV no siempre separa las dobles (2^(6−2): sobrevive ADEF, quedan
  AD = EF, AE = DF, AF = DE); y por qué la resolución V es la más poderosa. Todo se verificó con tablas de signos. También
  se vio que invertir todos los factores de un resolución IV da una réplica. Se actualizaron el subtítulo de la
  portada de la sección y la tarjeta 9 de la ruta de la clase. El resumen (tabla 8-29) se dejó. Quedan 105 diapositivas.
- La guía se revisó visualmente. El .pptx no se pudo rasterizar porque este equipo no tiene LibreOffice. La
  posición de las rayas se verificó con la geometría del gráfico.

### Pendiente
- Abrir en PowerPoint las diapositivas 30, 32, 50, 94, 100 y 106 y confirmar que las rayas caen sobre su valor del eje.
- Decidir si se agregan diapositivas con la tabla de la segunda fracción del doblez y el cálculo de ℓ′.
- Abrir en PowerPoint las diapositivas 67 a 69 (4 bloques) y revisar que se vean bien. La 67, «¿Cómo se arma la tabla de 4 bloques?»,
  se agregó a las 23:45 a pedido de Juan Esteban: muestra las 16 corridas con los signos de A, B, D y F, el cálculo de ABD y ABF,
  la pareja (signo de ABD, signo de ABF) y su bloque. La 68 se reemplazó para mostrar la notación en la tabla: filas «Signo de ABD»,
  «Signo de ABF» y «Pareja (ABD, ABF)». La presentación quedó con 104 diapositivas.

## 2026-10-30 (viernes, tarde) — Presentación combinada Montgomery + Gutiérrez

### Hecho
- Juan Esteban pidió una copia de la presentación de fraccionados que combine los dos libros: explicaciones
  detalladas y sencillas de Gutiérrez, términos de Montgomery que Gutiérrez no trae, y los ejemplos como
  demostraciones. Nuevo `scripts/tema-06/contenido_combinado.py` (copia de `contenido.py`, que queda intacto) y
  opción `./build.sh combinado` → `exposicion-tema-06/Tema6_Fraccionados_Montgomery_Gutierrez.pptx` (115
  diapositivas) y `Guia_Tema6_Fraccionados_Montgomery_Gutierrez.pdf`.
- Cambios frente a la versión de Montgomery: secciones reordenadas como Gutiérrez (el 2^(3−1) va antes de la
  resolución); nuevas «¿Cuántos efectos importan realmente?» (tabla 8.1), «¿Qué se gana y qué se pierde?» (los
  dos hechos y el criterio económico), alias comparando contrastes, atajo módulo 2 con relación definidora,
  interpretación de alias y tabla de vocabulario de ambos libros; resolución con las tres definiciones cortas;
  construcción en dos pasos con el ejemplo 8.1 (D = −ABC); «la otra mitad» de semiconductores (tabla 8.4:
  A 12.75, B 34.25, C 8.75, AB 8.75, mismas conclusiones); ejemplo de la vibración 2^(7−4) en cuatro
  diapositivas (Pareto, Daniel, mejor ANOVA idéntico a la tabla 8.15, cubo con mínimo 40.55); doblez como
  casos 1 y 2 de Gutiérrez; patrón W en aberración mínima; ruta de análisis Pareto + Daniel → mejor ANOVA →
  mejor tratamiento; referencias con ambos libros.
- Revisión visual de las diapositivas nuevas (PDF de LibreOffice rasterizado con PyMuPDF). Queda un desborde
  de 0.08 in en «Ejemplo 4 · Paso 3», que ya existía en la versión original.

### Pendiente
- Que Juan Esteban revise la presentación combinada y decida cuál se envía hoy (30 oct).
- Commit y push hechos el 30 oct.

## 2026-10-30 (viernes) — Lectura del cap. 8 de Gutiérrez–De la Vara

### Hecho
- Juan Esteban pidió leer el cap. 8 de Gutiérrez–De la Vara (fraccionados 2^(k−p), explicado de forma más
  sencilla) para adaptar la presentación a ese estilo. Leído completo (págs. 259–293) y resumido en
  `notas/gutierrez-de-la-vara/cap-08-factoriales-fraccionados-2k-p.md`, con una sección sobre el estilo de
  explicación (13 rasgos), el contenido por sección y una tabla de diferencias con Montgomery. Ejemplos
  recalculados en Python: vibración 2^(7−4) (A 10.20, C −16.50, E 22.60; SC 208.08, 544.5, 1021.52; SCT
  1840.24, igual a la tabla 8.15) y semiconductores 2^(5−1) (A 10.875, B 33.625, C 10.625, AB 7.125).
- Para seguir editando desde otro dispositivo, la indicación de estilo quedó en `CLAUDE.md` y al inicio
  de la ficha (nota «Para retomar desde otro dispositivo»).

### Pendiente
- Recibir las indicaciones de Juan Esteban sobre qué partes de la presentación cambiar con ese estilo.
- La presentación se envía hoy (30 oct); la exposición es mañana.

## 2026-10-28 (miércoles, tarde) — Papers de fraccionados en electrónica y física

### Hecho
- `git pull`: llegaron los libros de Excel de la medición definitiva (5A, 6A, 7A) y el recorte de la
  presentación de fraccionados.
- Juan Esteban preguntó si entre los papers candidatos había alguno de electrónica o física. No había
  ninguno (de los 20 de la lista del 3 oct, el más cercano es la soldadura láser simulada, n.º 17). Se hizo
  una búsqueda nueva en OpenAlex, Crossref y web; los resultados quedaron en la sección E de
  `bibliografia/papers-factoriales-fraccionados.txt` (refs. 21–33) y resumidos en
  `notas/tema-06-factoriales-fraccionados.md`.
- Se descargaron y leyeron 7 PDF (Liu 2010, Narula 2018, Figueroa 2023, Ning 2020, Verkouteren 1992,
  Bartsch 2018, Karimi 1997) para confirmar el diseño exacto. El mejor candidato de electrónica es
  Liu y Shrauner (2010): 2^(5−1), 16 corridas, grabado por plasma en un reactor MERIE, con los datos
  completos pero sin ANOVA (habría que calcularla). Con ANOVA impresa: Narula y Tan (2018) y
  Figueroa et al. (2023), ambos 2^(5−2) de resolución III.
- No se pudo abrir desde aquí el PDF de Yang y Liao (2009, celdas solares DSSC, IOP bloquea
  descargas automáticas) ni el de Mane et al. (2007, IOP con paywall); hay que probarlos en el navegador.
- Segunda pregunta: papers de **mecatrónica** con fraccionados. Quedaron en la sección F del mismo archivo
  (refs. 34–40). Se leyeron en PDF Şirinterlikçi et al. (2009, robot Fanuc, 2^(6−2) IV con ANOVA y
  residuales), Cui et al. (2023, motor PMSM, 2^(6−2) IV por FEM) y Macià et al. (2022, eyector neumático,
  2^(4−1) por CFD). Freeman y Bauer (2026, hexápodo, 2^(7−2) y 2^(7−3)) y Rosid y Tontowi (2021,
  impresora FDM) solo por resumen: SAGE y la revista indonesia no respondieron.

### Pendiente
- [ ] Decidir el paper del caso (vence hoy 28 oct). Opciones de electrónica/física: Liu 2010 (más limpio,
      calcular ANOVA), Narula 2018 o Figueroa 2023 (ANOVA ya impresa). Si no, los de la lista original
      (Cacua 2017 en español; Rezende 2018).
- [ ] Abrir en el navegador Yang y Liao (2009) para confirmar la fracción; sería el único de celdas solares.
- [x] Juan Esteban eligió el caso: **Cui et al. (2023), motor PMSM**; PDF en `exposicion-tema-06/`. Se leyó
      completo y se corroboró contra la presentación: usa el mismo 2^(6−2) IV del ejemplo 3 (E = ABC, F = BCD),
      Lenth/Pareto, cadenas de alias y la tabla de resoluciones. Lo que no cubre la presentación es lo que el
      paper hace después del tamizado (CCD, superficie de respuesta, lobo gris). Detalle y recálculo de
      efectos en `notas/tema-06-factoriales-fraccionados.md` y `scripts/tema-06/caso_cui.py`.
- Juan Esteban también adjuntó el PDF de Şirinterlikçi et al. (2009), robot Fanuc. Se leyó completo y se
      corroboró: es el mismo 2^(6−2) IV (I = SPWD = SMDI = PWMI ≡ ABCE = BCDF = ADEF), con gráfica de
      Daniel, error agrupado, ANOVA con p-valores, transformación logarítmica y lectura por cadenas. Se
      detectó una errata en la tabla 5 («SC = PW = MD» debe ser SD = PW = MI) y una inconsistencia de
      factor 4 entre los coeficientes de las ecuaciones 6–7 y las SS de la ANOVA. No publica los 16 datos.
      Detalle en `notas/tema-06-factoriales-fraccionados.md`.
- [ ] Para el informe: calcular ANOVA, residuales y supuestos del fraccionado de Cui (el paper no los trae) y
      decidir si se reportan las dos lecturas del Pareto (Lenth puro vs. error con 2 g.l.).
- [ ] Decidir entre Cui (datos sí, ANOVA no) y Şirinterlikçi (ANOVA sí, datos no), o usar los dos.
- [ ] Enviar el paper a los compañeros hoy 28 oct.

## 2026-10-28 (miércoles) — Tema 6: se quitan los diseños saturados

### Hecho
- A pedido de Juan Esteban se eliminaron de la presentación de fraccionados las 7 diapositivas de diseños
  saturados (definición, cuenta de grados de libertad, relación de definición del 2^{7−4}, qué significa eliminar
  un factor y sus 7 pasos, ejemplo 7 → 6 factores, tabla de factores eliminados, columnas mal eliminadas, saturados
  que existen). Queda una sola diapositiva, «¿Qué es un diseño de resolución III? El 2^{7−4}_{III}» (tabla y alias),
  porque el doblez y el ejemplo 5 se construyen sobre ese diseño. Se quitó el término del glosario, del índice
  («Doblez y Plackett-Burman»), del ejemplo 8-5 y del resumen final. Se aplicó sobre la versión compactada de la
  noche del 26 (112 diapositivas, commit cd3d82f): ahora **106** diapositivas; resolución III ocupa 85–97.

## 2026-10-27 (martes) — Libros de Excel para la medición definitiva

### Hecho
- Decisión del equipo: 9 réplicas por corriente, **una corriente por día**: 5 A el martes 27, 6 A el miércoles 28 y
  7 A el sábado 31 oct. (Ojo: es distinto del plan balanceado de la presentación del protocolo, diapositiva 8; el
  día queda confundido con la corriente, lo que hay que declarar en el informe.)
- Script nuevo `scripts/trabajo-practico/build_medicion_xlsx.py` → `trabajo-practico/medicion/Medicion_{5,6,7}A_Autocorrelador.xlsx`.
  Cada libro: Instrucciones, Configuración (τ0 107/76/54 fs, paso 10 µm, factor 0,65, fondo 2 por ala, α 0,05),
  Registro (fecha, encendido, temperatura, hora inicio/fin por corrida, duración, Δ entre inicios, potencia media,
  posición del pico, validez, Δτ_AC, τp, estado), Resumen (n, ȳ, S, CV, t0, valor P, IC 95 %, decisión, gráfica de
  τp en el orden de medición) y hojas R01–R09 más R10–R12 de reposición. Posiciones **fijas** 0–210 µm cada 10 µm
  (22 lecturas, como R12–R15 del piloto); solo se llena la potencia en W. Hojas de traza protegidas sin contraseña.
- Verificado con datos sintéticos y recálculo en LibreOffice: n, media, S, t0, P e IC coinciden con scipy; se
  excluye la traza marcada «No»; duraciones correctas. A 5 A el pico debe quedar cerca de 100–110 µm para que el
  barrido alcance las dos alas (2 Δτ_AC).

### Pendiente
- Tomar las mediciones y luego correr el ajuste sech² (adaptar `analiza_piloto.py` a los libros de medición).

## 2026-10-26 (lunes) — Tema 6: generadores, hipótesis por cadena, bloques, ejemplo CNC y resolución III; protocolo

### Hecho
- A pedido de Juan Esteban, la antigua diapositiva 57 («¿Qué generadores elijo?») se dividió en dos:
  **57 «¿Cómo se escogen los generadores?»**: ocho pasos escritos (p = k − log₂N; resolución requerida;
  diseño básico; una columna de interacción distinta por factor sobrante; multiplicar generadores →
  2^p − 1 palabras; resolución = palabra más corta; empate → aberración mínima; alias y asignación) con el
  2^{6−2} trabajado: E = ABC, F = BCD → IV; F = ABCD → DEF, III; E = F = ABCD → EF, II. Regla: generadores
  largos que compartan pocas letras; con 16 corridas no hay 2^{6−2}_V. **58 «¿Cómo se desempata entre
  diseños de igual resolución?»**: la tabla 8-13 (tres 2^{7−2}_IV) con cuatro pasos de comparación.
  Palabras verificadas en Python. 105 diapositivas, guía de 99 páginas.
- Ejemplo práctico del procedimiento (diapositivas 59–61, «Ejemplo didáctico», construido para la clase): pan
  con 5 factores (A levadura, B temperatura, C tiempo, D azúcar, E humedad), presupuesto de 8 corridas y una
  interacción temperatura × tiempo temida. Pasos 1–6: p = 2, se necesita IV, básico 2^3 (AB, AC, BC, ABC); las
  12 asignaciones posibles dan III (verificado en Python) → con 8 corridas IV es imposible. Decisión: opción 1,
  16 corridas con E = ABCD (resolución V); opción 2, 8 corridas con D = AB, E = AC y temperatura y tiempo en B y C
  (BC = DE es de las pocas cadenas sin efecto principal). 108 diapositivas, guía de 102 páginas.
- La diapositiva del ejemplo 8-5 («¿Cómo elijo un diseño para siete factores?») se amplió a dos, con los ocho
  pasos: **63 (pasos 1 y 2)** objetivo → resolución IV; tabla N = 8/16/32/64 (2^{7−4}_III no cumple: el 2^3 solo
  tiene 4 columnas; 2^{7−3}_IV, dobles en grupos de 3; 2^{7−2}_IV, 15 de 21 limpias; 2^{7−1}_VII) → el menor que
  cumple, 16 corridas. **64 (pasos 3 a 8)** básico 2^4; E, F, G en tres de las cuatro columnas de 3 letras
  (solo 4 de 165 elecciones dan IV; con ABCD aparece DEG); 7 palabras de 4 letras; sin empate en aberración;
  7 cadenas de dobles y alias de los principales; importantes en A–D, menores en E–G (proyección en 2^4).
  Todo verificado en Python. 109 diapositivas, guía de 103 páginas.
- Hipótesis por cadena (tras la diapositiva 68, «¿Cuál es la hipótesis del diseño?»), dos diapositivas nuevas con el
  ejemplo 1 (2^{4−1}, I = ABCD): **69 «¿Por qué se prueba la cadena completa?»** columnas A y BCD idénticas en las
  8 corridas; ℓ_A = (321 − 245)/4 = 19.00 estima A + BCD; «mundos posibles» que dan los mismos datos (solo A,
  solo BCD, reparto, cancelación → 0); H0: β_A + β_BCD = 0. **70 «¿Cómo se lee la decisión de cada cadena?»**
  decisión estadística (sobre la cadena) vs atribución (jerarquía, herencia, conocimiento; se declara); ANOVA
  del modelo reducido por cadena (A + BCD F0 = 222.15, p = 0.0045; C + ABD; D + ABC; AC + BD → AC y AD + BC → AD
  por herencia, B inactivo); si hay duda, fracción alterna o doblez. 111 diapositivas.
- A la 69 se le agregó en pantalla el párrafo de los «mundos posibles» (antes solo en la guía).
- Pregunta de Juan Esteban: si Daniel/Pareto/ANOVA solo ven cadenas, ¿cómo se sabe qué término produce el efecto?
  Respuesta en una diapositiva nueva, **71 «¿Cómo sé qué término de la cadena produce el efecto?»**: tres capas —
  antes de correr, la resolución (III/IV/V: qué mezcla se acepta); después, atribución razonada (jerarquía,
  herencia, conocimiento; se declara); para saberlo, más corridas — con la separación del ejemplo 1 combinando la
  fracción alterna del 8-3: A = 21.63 y BCD = −2.63, AC = −18.13 y BD = −0.38, AD = 16.63 y BC = 2.38 (la
  jerarquía y la herencia acertaron). Se quitó de la 70 la tarjeta «Si hay duda» (queda en la 71). 112 diapositivas.
- Bloques en fraccionados (antes una diapositiva, ahora dos), a pedido de Juan Esteban: **82 «¿Cómo se separa un
  fraccionado en bloques?»** qué es un bloque y qué es confundir; cinco pasos (cuántos bloques; cadenas; escoger
  una de solo triples — en el 2^{6−2} solo ABD y ABF lo son —; signo de ABD = A×B×D; ABD − → bloque 1, + → bloque
  2); atajo de letras en común (par → bloque 1, impar → bloque 2; abf y ae trabajados); tabla con las letras en
  común. **83 «¿Qué se pierde y qué se conserva al hacer bloques?»** se pierde la cadena ABD (fila de bloques,
  1 g.l.); las otras 13 cadenas quedan balanceadas (4 + y 4 − por bloque; tabla de la columna A); cuatro bloques:
  P, Q y PQ (3 g.l.), enlace con el ejemplo 4. Verificado en Python (bloque 1 = ABD −; 14 columnas balanceadas).
  113 diapositivas.
- Juan Esteban no entendía qué es un bloque: se agregó antes del procedimiento un **caso concreto** con el ejemplo 3
  (moldeo, 2^{6−2}_IV): **82 «¿Qué es un bloque? Un caso concreto»** la inyectora solo permite 8 corridas por turno
  (mañana y tarde), la tarde da +5; bloque = corridas en las mismas condiciones; el reparto ingenuo (8 primeras del
  orden estándar) mezcla el turno con D (tabla de las 16 corridas con el signo de D). **83 «¿Qué pasa con los
  efectos según cómo se reparta?»** con los datos del ejemplo 3 + 5 en la tarde: reparto ingenuo → D pasa de 1.38 a
  6.38 (parece activo); reparto por ABD → solo la cadena ABD pasa de 0.13 a 5.13; principales y dobles iguales.
  La 84 (procedimiento) quedó en términos de mañana/tarde. 115 diapositivas.
- **Ejemplo 4 (CNC, ej. 8-6) recorrido completo** (antes 2 diapositivas tras el enunciado, ahora 8): pasos 1–2
  (respuesta ln(desv.), supuestos → IV, III no sirve, V pide 64; 4 husillos → 4 bloques); paso 3 **bloques deciden
  16 vs 32**: en el 2^{8−4}_IV las 15 columnas son 8 principales + 7 cadenas de 4 dobles, sin cadenas de triples →
  4 bloques costarían 12 dobles; paso 4 generadores F = ABC, G = ABD, H = BCDE, 7 palabras, 7 cadenas de dobles con
  alias, 13 dobles solas; paso 5 **reparto en husillos**: P = ABE, Q = ABH (solo triples), PQ = EH; tabla de las 8
  corridas de cada husillo; solo EH queda desbalanceada (verificado); paso 6 gráfica normal de 28 efectos (sin las 3
  columnas de husillos) con Lenth ME = 0.116, SME = 0.223 (B > ME < SME, G en el límite); paso 7 AD vs BG, empate en
  jerarquía y herencia → conocimiento del proceso o doblez de A o D; paso 8 hipótesis y ANOVA 8-18 con énfasis en la
  fila de bloques: SS(ABE) + SS(ABH) + SS(EH) = 0.0201 (3 g.l.), sin F0; pasos 9–10 residuales (del libro, fig. 8-20),
  interacción AD con los promedios del cubo, mejor condición A bajo, B alto, fabricante 1 (0.828).
  Los 32 datos crudos (tabla 8-16) no están transcritos; todo se rehízo desde la tabla 8-17 de efectos. 121 diapositivas.
- Resolución III, «¿Cómo obtengo diseños para menos factores?» (antes una diapositiva) ahora en cuatro:
  **98 «¿Cómo se elimina un factor de un diseño saturado?»** tabla del 2^{7−4} con G = ABC (se borra); cinco pasos:
  partir del saturado, borrar la columna, relación = palabras sin G (7 de 15), alias A = BD = CE (pierde FG),
  la columna liberada estima AF + BE + CD. **99 «¿Qué diseño queda según cuántos factores se eliminen?»** tabla
  6/5/4/4/3 factores con relación de definición, alias de A y lo que estiman las columnas libres; lección: con 4
  factores quitar D, E, F (conservar G = ABC) da 2^{4−1}_IV, quitar E, F, G solo da III. **100 «¿Qué pasa si se
  eliminan mal las columnas?»** A, C, E (ACE es palabra → 2^{3−1} repetido, tabla con la corrida duplicada) frente
  a A, B, C (2^3 completo). **101 «¿Qué diseños saturados existen?»** 2^{3−1}, 2^{7−4}, 2^{15−11}, 2^{31−26}.
  Verificado en Python. 124 diapositivas.
- Protocolo del autocorrelador (presentación por nivel, ahora **13** diapositivas), a pedido de Juan Esteban tras
  preguntar qué es «la deriva de ȳₖ» y por qué no basta una corriente por día: la 7 («¿Por qué se sortea el orden
  dentro del día?») ahora define ȳₖ y Sₖ, da el ejemplo de deriva +2 fs por traza (agrupado: sesgos +2, +8, +14 fs y
  Sₖ chica; sorteado: se reparte) y el matiz de que el sorteo no quita el nivel promedio de la deriva (se corrigió
  «cada ȳₖ sin sesgo»). Nueva 8 «¿Por qué no medir una corriente por día?»: ejemplo lunes 0 / martes +6 / miércoles
  −4 fs (sesgos 0, +6, −4 frente a +0,67 en las tres con el plan balanceado), Sₖ chica, un mal día cuesta una
  corriente, lo que ahorra (poco). PDF regenerado con LibreOffice (antes se exportaba con PowerPoint).
- Tema 6, resolución III (diapositivas 96–101), más texto en pantalla: nueva 96 «¿Qué son los diseños de resolución III
  y los diseños saturados?» (definiciones, cuenta de grados de libertad con N = 8, las cuatro partes del subtema); la
  del 2^{7−4} explica cómo se construye; la de la relación de definición explica qué es una palabra, cómo se obtienen
  (D = AB ⇒ I = ABD; ABD·ACE = BCDE) y para qué sirve al eliminar; nueva 99 «¿Qué significa eliminar un factor y
  cuál es el procedimiento?» (definición + 7 pasos); la de eliminar G pasa a ser el ejemplo con esos 7 pasos; la
  tabla de factores eliminados lleva texto y tarjetas. Ahora **126** diapositivas.

### Hecho (continuación, sesión de la noche)
- Pregunta de Juan Esteban sobre la frase del ejemplo 8-6 «no puede correrse en cuatro bloques sin confundir cuatro
  interacciones de dos factores con los bloques»: se explicó qué es «confundir» (misma columna de signos → el contraste
  mide la suma; entre factores se llama alias, con el bloque se llama confundido con bloques) y se dejó en la
  presentación, en la diapositiva del paso 3 de la CNC (ahora **78**): tarjeta «¿Qué es confundir?», tarjeta «¿Por qué
  4 bloques cuestan 3 columnas?» y la cita textual de Montgomery; la guía lleva el razonamiento completo.
- Barrido de la presentación de fraccionados para quitar información repetida o saturada (a pedido de Juan Esteban:
  se estaba alargando). De **126 a 112** diapositivas, sin quitar ejemplos ni teoría; solo fusiones y recortes:
  resolución + supuestos (13+15); alias + principal/alterna/familia (18+19); «¿por qué en secuencia?» absorbida por las
  opciones de Box (31→32); fracción un cuarto + 2^{6−2} (38+39); «¿cómo se sabe qué importa antes de correr?» absorbida
  por «¿qué significa proyectar?» (42→48); notación del café (44, repetía las diapositivas 10, 11 y 18) eliminada;
  resumen de proyección del 2^{6−2} absorbido por «¿por qué importa si forman palabra?» (50→49); decisión por cadena +
  «¿qué término produce el efecto?» (70+71, la tabla de separación ya estaba en la 35); proyección general absorbida
  por la asignación de factores (80→81); procedimiento de bloques + «qué se pierde y conserva» (84+85); definición de
  resolución III/saturados + tabla de saturados (96+103); doblez + «¿cómo se resuelven las dudas?» (104+116);
  Plackett-Burman + alias parciales/proyectividad (111+113); resolución IV + obtención desde III (118+119). Recortes:
  bullets de enunciado repetidos en 23 y 27, tarjetas escasez/jerarquía/herencia de Lenth (ya en la decisión por cadena).
- Se revisaron las 15 diapositivas modificadas exportándolas desde PowerPoint (PNG). Dos avisos de desborde (+0.1 in)
  en «relación de definición del 2^{7−4}» y «qué diseño queda según cuántos factores» ya existían antes del barrido.
- PPTX y guía regenerados (`./build.sh`); numeración nueva: CNC 76–84, resolución III 85–104, IV y V 105–108.

### Pendiente
- Seguir revisando la presentación de fraccionados desde la diapositiva 93 (doblez, Plackett-Burman, resolución IV y V).
- Hacer commit y push del barrido (contenido.py, pptx, guía) para que Sebastián lo vea.
- Re-exportar desde PowerPoint el PDF del protocolo (el actual salió de LibreOffice) si se quiere el acabado anterior.
- Unir las presentaciones de 2^{k−p} (106) y 3^k (69) y revisar con Sebastián la duración de la exposición (31 oct);
  envío de la presentación el 30 oct y del paper del caso el 28 oct (cualquier hora de ese día; el reglamento no fija hora).

## 2026-10-26 (lunes) — Presentación aparte de los diseños 3^k (capítulo 9)

### Hecho
- Juan Esteban avisó que la exposición también debe cubrir los fraccionados 3^k, es decir todo el capítulo 9.
  Se leyó completo el capítulo (págs. 363–391) sobre el escaneo y se construyó una **presentación aparte**,
  `exposicion-tema-06/Tema6_Factoriales_3k.pptx` (69 diapositivas) con su guía
  (`Guia_Tema6_Factoriales_3k.pdf`, 51 páginas), con la misma estructura y estilo de la de fraccionados:
  1 propósito y vocabulario; 2 componentes de interacción (AB, AB², W, X, Y, Z, convención de exponentes,
  regla L mod 3); 3 diseños 3² y 3³ (ejemplo 1: problema 9-6; ejemplo 2: ejemplo 9-1 del jarabe);
  4 confusión en tres bloques (ejemplo 3: ejemplo 9-2; ejemplo 4: problema 9-3 réplica I en tres días con
  AB²C, problema 9-9); 5 nueve y 3^p bloques; 6 fracción un tercio (alias por I e I², cuadrado latino,
  diseño básico ec. 9-5, 3^{4−1}; ejemplo 5: problema 9-12, fracción I = ABC de las botellas comparada con la
  réplica completa); 7 fracción general 3^{k−p} (3^{4−2}, tablas 9-7 y 9-8, juicio del libro); 8 niveles
  mixtos (tablas 9-9 a 9-13; ejemplo 6 didáctico con datos inventados); 9 cierre. Cada ejemplo abre con
  su enunciado y lleva la etiqueta del tema.
- Infraestructura: los bloques comunes pasaron a `scripts/tema-06/bloques.py`; `render_pptx.py` y
  `render_guia.py` leen el módulo que indique la variable `CONTENIDO` y un dict `META` (título, pie);
  nuevo bloque `img` para figuras png; `doe3.py` (3^k: componentes por L mod 3, bloques, alias,
  relación de definición, SS, contrastes L/Q, ajuste cuadrático) y `figuras_3k.py` (matplotlib →
  `exposicion-tema-06/figuras-3k/`). `build.sh 3k` genera la segunda presentación.
- Verificado contra el libro: ANOVA del ejemplo 9-1 (todas las SS y F), componentes W, X, Y, Z
  (3804.11, 221.78, 584.11, 18.78), ejemplo 9-2 (SS_bloques = SS_AB² = 10.89), componentes del 5-5
  (33.34 y 28.00), bloques del 3^4 (fig. 9-8), los 13 componentes del 3^7, alias del 3^{3−1} y del
  3^{4−2} (tabla 9-8), tabla 9-6, modelo del problema 9-6 (inciso c). Erratas encontradas: los valores p
  de AB, AC y BC de la tabla 9-2 no corresponden a sus F (son 0.016, 0.007 y 0.0003); el libro imprime
  los nombres de Y y Z intercambiados (ordena los totales J de 2 a 0); el modelo de la boquilla 2 de la
  tabla 9-3 no reproduce los datos de la tabla 9-1 (se reajustó); en la tabla 9-11 MS_B debe ser MS_X.
- Se dejó fuera: la parte de problemas (9-5) salvo los usados como ejemplos.

### Pendiente
- [ ] Revisar la presentación de 3^k con Juan Esteban (dudas, recortes) igual que se hizo con la de fraccionados.
- [ ] Cuando las dos estén listas, unirlas en una sola presentación y guía (pedido explícito: después).
- [ ] Decidir con Sebastián el reparto y la duración: 104 + 69 diapositivas es demasiado para una sesión.

## 2026-10-25 (domingo, tarde) — Reestructura de la exposición del tema 6

### Hecho
- Se releyó completo el capítulo 8 de Montgomery (págs. 303–350) sobre el escaneo.
- A pedido de Juan Esteban la exposición se reorganizó en el orden del capítulo: 1 propósito, vocabulario y
  tabla del 2^k; 2 resolución (definición formal, regla de la palabra más corta, supuestos que exige cada
  una, sin adelantar 8-5 y 8-6); 3 fracción un medio (familia, construcción, proyección, ejemplos 8-1 y 8-2);
  4 secuencias (fig. 8-11, fracción alterna del 8-3, confirmación); 5 fracción un cuarto (definición,
  construcción tabla 8-9, alternas, proyección, ejemplo 8-4 con dispersión y cubo); 6 caso general (elección,
  ejemplo 8-5, protocolo, modelo, hipótesis, ANOVA, Lenth, supuestos, proyección y asignación de factores,
  bloques fig. 8-18, ejemplo 8-6 CNC); 7 resolución III (saturados, relación de definición del 2^(7−4),
  eliminar columnas, doblez de un factor y completo, ejemplo 8-7, relación de definición del doblez,
  Plackett-Burman: construcción, alias parciales, proyectividad, ejemplo 8-8); 8 resolución IV y V (diseños
  mínimos, obtención por doblado, doblez de un IV, resolución V, fracciones irregulares, doblez parcial).
  Minitab y cierre quedaron como secciones 9 y 10 (98 diapositivas). Después, a pedido de Juan Esteban,
  se quitó la sección de Minitab y toda mención a Minitab en la teoría: la exposición es solo teoría,
  90 diapositivas, cierre como sección 9. La versión con Minitab no llegó a commit.
- Tema 6: cada ejemplo (1 a 6 y la fracción alterna del 1) abre con una diapositiva de enunciado
  completo: situación, factores, restricciones, objetivo y lo que se pide. Quedan 97 diapositivas y
  una guía de 91 páginas.
- Tema 6: las gráficas normal y seminormal de efectos (ejemplos 1, 2 y repaso 6-2) llevan la recta de
  Daniel, ajustada solo con los efectos inactivos, y los activos resaltados: lejos de la recta → modelo,
  sobre la recta → error (primera clasificación para el ANOVA).
- Tema 6: la proyección del 2^{6−2} se explica en tres pasos: «¿Qué significa proyectar?» (contar
  combinaciones; A, B, C → dos réplicas de un 2^3, 8 g.l. de error puro), «¿Por qué importa si forman
  una palabra?» (ABCD y ABEF dan 2^4 completo; ABCE da 8 × 2) y el resumen. Quedan 99 diapositivas y
  una guía de 94 páginas.
- Tema 6: antes de la proyección del 2^{6−2} se agregaron «¿Cómo se sabe qué factores importan antes de
  correr?» (supuestos → fracción → Daniel → proyección; doblez si los activos forman palabra) y un ejemplo
  didáctico del café, 2^{3−1} con I = ABC y datos inventados sin error: notación, caso 1 (C inactivo,
  proyección en 2^2) y caso 2 (ℓ_C = 8 ambiguo entre C y AB; la fracción alterna da C = 0, AB = 8).
  Quedan 104 diapositivas y una guía de 99 páginas. Luego se le agregó al ejemplo del café su diapositiva
  de enunciado (presupuesto de 4 corridas, los dos casos, objetivo y lo que se pide): 105 diapositivas,
  guía de 100 páginas.
- Tema 6: cada diapositiva de contenido lleva arriba una etiqueta naranja «Tema N · sección» (la ruta
  dice «Introducción») para repartir la exposición; en la guía, «diapositiva N · tema N».
- Tema 6, ejemplo 3: la diapositiva de efectos se dividió en «¿Qué efectos son activos?» (gráfica normal
  de la fig. 8-12 con recta de Daniel, Pareto, herencia para AB + CE, zona gris AD + EF y ABF con Lenth
  ME = 2.41, SME = 4.89) y «Modelo y ANOVA». 106 diapositivas, guía de 101 páginas. La tabla de
  efectos de «Modelo y ANOVA» muestra las 15 cadenas, como la tabla 8-11 (antes solo las 8 mayores y C no salía).
- Tema 6: se quitó el análisis de dispersión del ejemplo 3 (residuos contra C, F* de Box y Meyer, Bartlett,
  cubo de rangos) por no ser teoría de fraccionados. Las tres diapositivas quedaron en una: «Proyección en A y
  B e interacción» (cuatro réplicas de un 2^2, 12 g.l. de error puro = error del ANOVA; fig. 8-13). 104
  diapositivas, guía de 98 páginas.
- Numeración de ejemplos: 1 filtración (8-1/8-3), 2 circuito (8-2), 3 moldeo (8-4), 4 CNC (8-6), 5 ojo
  (8-7), 6 Plackett-Burman (8-8). Cálculos nuevos verificados contra el libro: efectos del PB (C = 13.667,
  errata confirmada), cubo del 8-4 (rango 10, errata), relaciones de definición, 28 de 35 subconjuntos del
  2^(7−3), bloques del 2^(6−2) (adef, errata de la fig. 8-18).
- Se regeneraron la presentación y la guía (`scripts/tema-06/build.sh`) y se revisaron las diapositivas
  nuevas exportadas con PowerPoint.

### Pendiente
- [ ] Revisar con Sebastián la nueva estructura y la duración (98 diapositivas para la exposición del 31 oct).
- [ ] Los pendientes anteriores del tema 6 siguen: Minitab real, paper del caso (28 oct), envío el 30 oct.

## 2026-10-25 (domingo) — Presentación del protocolo: verificación por nivel

### Hecho
- `git pull`: llegó el commit de Sebastián con el piloto del 24 oct (libro, análisis, informe PDF).
- Se revisó el cálculo del eje de retardo del piloto a pedido de Juan Esteban: τ = 2Δx/c (6,67 fs/µm)
  está bien; el análisis no necesita el cero absoluto (el FWHM es una diferencia de cruces y el ajuste
  tiene el centro libre); el Excel centra en el punto medio de los cruces a 0,5, que coincide con el pico
  teórico en trazas simétricas. R08–R15 son simétricas (semianchos iguales dentro de pocos fs); R01 no.
  Con paso de 10 µm (66,7 fs) el máximo leído puede caer hasta 33 fs lejos del pico real; por eso el
  centro ajustado es mejor que la lectura máxima.
- Juan Esteban planteó que el experimento es una **verificación por nivel**, no un diseño de un solo
  factor: cada corriente tiene su patrón (107/76/54 fs) y su propia hipótesis, y las réplicas se cuentan
  por hipótesis. Se le dio la razón con una salvedad: el sorteo del orden y el balance por día se
  conservan (las tres muestras comparten instrumento y deriva; agrupar las réplicas de una corriente
  sesga esa misma prueba). La igualdad de varianzas no es supuesto de la prueba por nivel (solo para
  una S combinada opcional); tres pruebas → Bonferroni solo para la afirmación global; la comparación
  entre niveles queda como diagnóstico descriptivo (razón media/τ0 crece con la corriente).
- Presentación nueva `trabajo-practico/protocolo/Protocolo_Experimentacion_Por_Nivel.pptx` (24
  diapositivas; luego reducida a **15** a pedido de Juan Esteban: sin la comparación con el diseño de un solo
  factor, sin Bonferroni ni mapa del informe; modelo + hipótesis, réplica + lo fijo y análisis + supuestos fusionados;
  luego **18** con tres diapositivas pedidas por Juan Esteban: base de δ = 10 fs y potencia 0,90 (regla de
  precedencia, error de la forma supuesta 8,8 %, costo de subir la potencia; figura potencia contra δ), esquema de
  los nueve casos con el caso 2 resaltado, y por qué se mezclan las corrientes dentro del día (deriva, independencia);
  después **19**: en la de δ se añadió el margen del fabricante (tabla 4 a 7 A: límite < 80 fs, resultado 70 fs →
  regla 2, δ = 10 fs) y la potencia real del plan (0,96 con n = 9), y una diapositiva nueva con la base de α y la
  potencia (consecuencias de cada error, tabla de n por α × potencia, límites: β nunca cero, β depende de δ, n no
  quita el sesgo). Aclarado a Juan Esteban: lo que debe ser pequeño es β; la potencia, cuanto mayor, mejor;
  finalmente reducida a **12** con texto mínimo en pantalla y el detalle en las notas del orador: modelo +
  hipótesis + nueve casos en una; réplicas + δ + α y potencia en una; orden sorteado + por qué se mezclan en una;
  análisis + supuestos + decisión en una; Minitab + calendario en una;
  por decisión de Juan Esteban se quitó de cada réplica el bloqueo del haz y la búsqueda del pico (hay señal y el
  autocorrelador no se desalinea): la réplica es corriente fijada de nuevo + barrido nuevo desde más allá del extremo,
  siempre en el mismo sentido; el láser no se apaga entre réplicas (el encendido entra a nivel de día); mismo estilo de la exposición del 17 oct, títulos en pregunta, H0/HA, supuestos gráficos
  y analíticos, rutas de Minitab) y su PDF. Generador `scripts/trabajo-practico/render_protocolo_pptx.py`
  + `figuras_protocolo.py` + `build_protocolo_pptx.sh`; figuras del piloto en `protocolo/figuras/`.
  Cifras del JSON del piloto: σ = 7,13 fs, δ = 10 fs, n = 8 por corriente (plan 9: 3 días × 3), δ_det 8,8 fs.
- Revisión visual: exportada a PDF con PowerPoint de Windows vía PowerShell (COM) y renderizada con
  pymupdf; corregidos un subíndice anidado, encabezados partidos, un título largo y rótulos de figura.
- Se instaló `openpyxl` en `.venv` (lo requiere `analiza_piloto.py`).

### Pendiente
- [ ] Mostrar la presentación a Sebastián y acordar si reemplaza al protocolo PDF del 23 oct (que aún
      dice barrido ±500 fs, paso ≤ 5 fs e hipótesis «por definir») o si se actualiza también el PDF.
- [x] Resolución del micrómetro: **10 µm**, confirmada por Juan Esteban el 25 oct. El paso no se afina:
      4–5 lecturas en el FWHM (piloto). El ajuste sech² de toda la traza queda como estimador principal
      (EE del ajuste 1–5 fs por traza, R² > 0,99). Al llenar Configuración del libro, poner `resol` = 10.
- [ ] Confirmar en el laboratorio el brazo de 2 pasos (diapositiva 14).
- [x] Commit y push de la presentación y los scripts.

## 2026-10-24 (sábado) — Excel del piloto y del cálculo de réplicas

### Hecho
- `git pull`: llegó el commit de Sebastián con el protocolo, la teoría y la ficha del cap. 2 de
  Gutiérrez–De la Vara. Conflicto en esta bitácora resuelto conservando ambas entradas.
- Libro `trabajo-practico/piloto/Piloto_Replicas_Autocorrelador.xlsx`, generado por
  `scripts/trabajo-practico/build_piloto_xlsx.py` (xlsxwriter). Hojas:
  - Configuración: unidad del desplazamiento (µm por defecto), pasos (τ = 2Δx/c), factor 0,65,
    fondo, suavizado, corrientes, α, potencia, colas, datos del fabricante para δ, horas por día.
  - Registro piloto: orden sorteado de las 15 trazas (semilla 20261024), horas, potencia, validez.
  - R01–R15: se pegan desplazamiento y potencia óptica (hasta 4000 puntos). Calcula el retardo, la
    traza sin fondo y normalizada, los cruces a media altura con interpolación lineal, Δτ_AC, τp y
    el estado; dos gráficas (cruda y normalizada con el FWHM).
  - Resumen piloto: n, media, S y CV por corriente; diagrama de puntos y τp contra el orden.
  - Réplicas: σ = √[(n−1)/χ²] · S mayor; δ por la regla de precedencia; n por la curva OC numérica
    (aproximación normal de la t no central); reparto en 3 o 4 días, capacidad y δ detectable.
  - Plan semana: orden sorteado por día según el n calculado. Ejemplo: traza simulada de 85 fs.
- Verificación: recalculado con LibreOffice 24.2 (AppImage en `~/apps`, librerías de Debian
  bookworm extraídas sin sudo; lanzador `~/.local/bin/soffice`). Con 15 trazas sintéticas, τp, S,
  factor (1,5576), σ, n y δ_det coinciden con Python/scipy (n exacto = n del libro en 147 de 148
  casos de d). Solo quedan #N/A intencionales en columnas de gráficas.
- El FWHM directo no tiene sesgo sin ruido; con 1 % de ruido, −0,5 fs en promedio. El suavizado
  ensancha la traza: dejar la ventana en 1 y no cambiarla.

- Juan Esteban fotografió la hoja de pruebas de fábrica (fotos en `notas/`; transcritas en
  `notas/laser-carmel-x-ficha-tecnica.md`). Tabla 5: ancho por corriente de bombeo; no hay tolerancias
  → patrón sin varianza conocida (t de una muestra). **Niveles: 5, 6 y 7 A, τ0 = 107, 76 y 54 fs**
  (7,23 A queda fuera: el controlador llega a 7,12 A). Discrepancia a 7 A: tabla 4 = 70 fs, tabla 5 = 54 fs.
- El Excel quedó con esos valores: corrientes y τ0 precargados, τmáx = 80 fs solo en 7 A (regla 2 con
  guarda τmáx > τ0; antes τmáx = 90 en las tres daba δ negativo en 5 A), potencia de fábrica como
  referencia, τ0 y media − τ0 en el Resumen con marca roja en el diagrama de puntos.
- **Toma manual con micrómetro** (Juan Esteban): 300 filas por traza, lecturas en mm, fondo con 3 lecturas
  por ala, guía de muestreo por corriente en Configuración (Δτ_AC en el micrómetro: 24,7 / 17,6 / 12,5 µm;
  paso fino ≈ Δτ_AC/6, grueso 3×, barrido ±3 Δτ_AC, ≈ 22–30 lecturas), criterios nuevos (≥ 5 lecturas dentro
  del FWHM, recorrido ≥ 1,5 Δτ_AC por lado) y revisión de que las posiciones vayan en un solo sentido. En
  simulación con ese muestreo el sesgo del FWHM interpolado es < 0,6 fs (dispersión 1–2 fs). Archivo de
  0,76 MB (antes 7,3 MB).
- Juan Esteban: con el montaje solo caben **16–17 lecturas en la zona de solapamiento**; se toman 20 en total
  con algunas en las colas. La guía se rehízo así: 16 lecturas con paso uniforme en ±1,5 Δτ_AC (paso de
  4 / 3 / 2 µm en 5 / 6 / 7 A, ≈ 5–6 lecturas dentro del FWHM) más 2 por ala, a ±2 y ±3 Δτ_AC (49/74,
  35/53 y 25/37 µm). Fondo = 2 lecturas por ala; recorrido mínimo 2 Δτ_AC. Simulación: si las colas quedan
  a 1 Δτ_AC el fondo sale alto y τp sale ≈ −1,5 fs; con ±2–3 Δτ_AC el sesgo es +0,4 a +0,9 fs y la
  dispersión 0,7–1,6 fs. Excel = Python en las 15 trazas de prueba (diferencia < 10⁻⁹ fs).
- Unidades fijas a pedido de Juan Esteban: posición del micrómetro en **µm** (6,6713 fs/µm) y potencia
  óptica de la traza en **µW** (la potencia media del láser en el Registro sigue en mW).
- **Piloto medido** (tarde-noche): 15 trazas con paso de 10 µm (66,7 fs; no se pudo afinar), 17–22
  lecturas, 4–5 dentro del FWHM. El equipo descarta R02–R07 (error de medición) y conserva R01 y R08–R15.
  Libro usado guardado como `trabajo-practico/piloto/Piloto_Replicas_Autocorrelador.xlsx` (no se toca);
  copia revisada `Piloto_Replicas_Autocorrelador_analisis.xlsx` generada con
  `build_piloto_xlsx.py --desde … --analisis … --descartar R02..R07 --excluir R01`.
- Revisión del libro (celdas con fórmula): R02–R07 seguían «Sí» → marcadas «No»; la duración media usaba
  las 15 trazas → ahora solo pares válidos consecutivos (6,1 min, antes 7,5); el fondo usaba el conteo de
  la columna A → `#DIV/0!` en R07, ahora usa el de B; `R14!D5` editada por accidente (sin efecto),
  restaurada; formato científico para fondo/máximo (potencias leídas ≈ 1e-5, parecen W). Hoja nueva
  **Ajustes** (FWHM y ajuste por mínimos cuadrados, sech² y gaussiano, por traza; valores de scipy) y
  selector «Estimador de τp» en Configuración que alimenta Resumen/Réplicas/Plan.
- **R01 no muestra la autocorrelación** (pico 10× menor, R² = 0,22, τp del ajuste 19 ± 43 000 fs). Con ella
  la S de I2 sube a 60–90 fs y n > 3000. Juan Esteban decidió **excluirla del todo**: en la copia está «No»
  («Excluida: sin señal de autocorrelación») y el informe solo la lista entre las 15 trazas. Las potencias
  se leyeron en **W** (no µW): no afecta ningún cálculo (traza normalizada, ajuste con A y B libres); libro
  e informe etiquetados en W.
- Resultados (sin R01, ajuste sech²): I1 198,4 fs (S 4,58, n 5), I2 144,1 (1 traza), I3 148,8 (S 2,46, n 2);
  gaussiano ≈ +11 %. Fábrica: 107/76/54 → razón 1,85–2,76, creciente con la corriente (pista: dispersión en
  el vidrio del montaje; verificar también el factor 2 de τ = 2Δx/c y el chirp del láser).
- **Réplicas**: σ = 1,558 × 4,58 = 7,13 fs, d = 1,40, **n = 8** por corriente (t no central exacta = libro);
  FWHM da 5–6. 6,1 min/traza → 48/día. Plan: 3 días × 3 réplicas por corriente y día = 27 trazas (≈ 55 min/día),
  δ_det = 8,8 fs; jueves de reserva. Informe en `trabajo-practico/piloto/Informe_Piloto_Replicas.pdf`
  (`analiza_piloto.py` + `render_informe_piloto.py` + `build_informe_piloto.sh`, Chrome).

### Pendiente
- [ ] Confirmar la resolución de lectura del micrómetro (celda «resol» de Configuración): con divisiones de
      10 µm no se resuelve la traza de 7 A (Δτ_AC = 12,5 µm); hace falta leer a 1–2 µm.
- [ ] El protocolo (PDF) aún dice barrido ±500 fs con paso ≤ 5 fs, «tres corrientes por definir» e
      hipótesis «por definir»: actualizarlo con 5/6/7 A, τ0, toma manual y la t de una muestra.
- [ ] Confirmar en el laboratorio que el brazo es de un retrorreflector (2 pasos).
- [ ] Esta noche: llenar Configuración (corrientes, datos del fabricante), leer n en Réplicas,
      confirmarlo en Minitab y copiar el Plan semana como valores.
- [ ] Los pendientes del 23 oct que hablan de calibrar el eje de retardo y de 13 trazas/día quedaron
      obsoletos (el protocolo final no los incluye).

## 2026-10-23 (viernes) — Protocolo del diseño de comparación simple para la asesoría del 24 oct

### Hecho
- `git pull`: llegó un commit de Sebastián que ignora las fotos de clase de WhatsApp (`.gitignore`).
- Juan Esteban informa que el autocorrelador ya mide la autocorrelación de los pulsos y que el láser
  es el **Calmar Carmel CFL-05RFFUNC** (780 nm, 0,5 W). Se buscó en la red el ancho de pulso del
  fabricante para varias corrientes: **no existe**; Calmar da un solo máximo (< 90 fs, sech², 0,65)
  en el punto nominal y el sufijo UNC no está documentado. Detalle en
  `notas/laser-carmel-x-ficha-tecnica.md`.
- Se escribió el protocolo del experimento (PDF) en
  `trabajo-practico/protocolo/Protocolo_Comparacion_Simple_Ancho_de_Pulso.pdf`, generado por
  `scripts/trabajo-practico/render_protocolo.py` + `build_protocolo.sh` (Chrome, como la guía del
  tema 6). Una primera versión proponía hipótesis (t de una muestra, una cola contra 90 fs; dos
  corrientes como t pareada) y tablas de n; Juan Esteban aclaró que el láser es un pedido a la
  medida (sufijo UNC), ajustable de 0 a 7,12 A, con **hoja de pruebas de fábrica propia** que da el
  ancho de pulso a cada corriente nominal, y **decidió no fijar ninguna prueba de hipótesis hasta
  tener esos valores exactos**. La versión final (15 págs.): lo que ya se sabe del fabricante;
  formularios en blanco para los datos que faltan (numeral 1 identidad del equipo y numeral 2
  ancho por corriente, indispensables; 3 y 4 complementarios); hipótesis marcadas "por definir";
  definición de réplica, piloto de 5 trazas y n pendiente; procedimiento de medición completo con
  hoja de registro y reglas de exclusión; análisis descriptivo y supuestos; cronograma; lista de
  aprobación.
- Juan Esteban confirmó datos del equipo: 780 nm, 50 MHz, salida en espacio libre, serie 881139. Se
  llenaron en el numeral 1 del protocolo y en la ficha del láser.
- A pedido de Juan Esteban se generó la **teoría completa del diseño de comparación simple** en PDF
  (33 págs.): `trabajo-practico/teoria/Teoria_Diseno_de_Comparacion_Simple.pdf`, con
  `scripts/trabajo-practico/render_teoria.py` + `build_teoria.sh` (markdown → HTML, fórmulas con
  KaTeX desde CDN, PDF con Chrome). Parte I: ficha del cap. 2 de Montgomery; parte II: ficha nueva
  del cap. 2 de Gutiérrez–De la Vara (`notas/gutierrez-de-la-vara/`, leída del PDF con texto);
  parte III: mapa de decisión, una o dos colas, secuencia del análisis, fórmulas en Python y
  errores frecuentes.
- **Noticia:** el láser será retirado del laboratorio. Juan Esteban pidió tomar todos los datos antes del
  30 oct 2026, en 3 o 4 días con varias réplicas por día, y dejar días libres para desmontar el montaje.
  El protocolo (16 págs.) quedó con: situación en la portada y el resumen; plan de 3–4 sesiones (lun 26 a
  jue 29 oct) con 5 réplicas nominales + 4 por cada una de dos corrientes reducidas por sesión (13 trazas/día);
  puesta a punto incluida en la sesión 1; medición a tres corrientes aunque la hoja de pruebas no aparezca;
  potencia calculada a posteriori; **sin medición de temperatura ni humedad** (no hay medidores; se anota la
  hora y se declara como limitación); cronograma reescrito; sin casillas de firma.
- El protocolo tiene ahora un **anexo A de ecuaciones** (KaTeX): deconvolución y eje de retardo,
  estimadores, estadísticos candidatos (t de una muestra, IC, pareada, F, t combinada, Welch, χ²), las
  cuatro formas del número mínimo de réplicas (curvas OC, aproximación normal, t no central, error
  máximo E) y una tabla de la δ detectable con el plan de 3–4 sesiones según σ. 16 págs.
- La teoría (parte III) tiene ahora el **esquema de los nueve casos**: árbol de decisión en SVG
  (parámetro → una o dos poblaciones → pareadas → varianza conocida → varianzas iguales), tabla de
  los nueve casos con H0, estadístico, distribución, rechazo, IC y fuente, y el protocolo común por
  grupo de casos. 25 págs.
- **Plan definitivo acordado con Juan Esteban** (17 págs.): prueba piloto separada el sábado 24 oct (15 trazas,
  5 por corriente en orden sorteado, cronometradas; σ previa = la mayor S de las tres); esa noche n por curva OC con σ previa
  conservadora (1,56·S, límite superior del 80 % con n = 5), δ = 10 fs, α = 0,05, potencia 0,90; tres sesiones
  lun 26 a mié 28 con 13 trazas/día (5 N + 4 R1 + 4 R2), orden completamente aleatorizado dentro del día;
  jueves 29 de reserva. El día no es factor: balanceado, queda en el error con opción de bloquear después.
  Prohibido agrupar las réplicas por corriente; compromiso de pares consecutivos si el cambio es lento.
- Se dejó por escrito en la sección 4 del protocolo la justificación de δ = 10 fs (error sistemático de la
  forma supuesta ≈ 8 fs; 11 % de potencia pico; alcanzable con el plan) y la distinción entre la δ que
  importa (entrada de la curva OC, decisión de ingeniería) y la δ detectable (salida con n fijo por el plazo);
  la tabla del sábado por la noche tiene casillas para ambas y para la comprobación δ_det ≤ 10 fs.
- A pedido de Juan Esteban, el anexo A del protocolo quedó **solo con las fórmulas del caso 2** (una media
  frente al valor del fabricante, varianza desconocida): se quitaron la t pareada, la F, la t combinada, Welch,
  χ² y las versiones de dos muestras del tamaño de muestra; la tabla A.5 es solo de una muestra (n = 12, 15, 20).
- **Corrección importante:** las tres corrientes del diseño son **nominales**, cada una con su patrón en la
  hoja de pruebas (no "una nominal y dos reducidas", que venía de la versión sin hoja). Se corrigió en todo el
  protocolo: 5 réplicas por corriente y por día (15 trazas/día), n = 15 por corriente en tres días (20 en
  cuatro), piloto de 5 por corriente, sorteo de I1×5, I2×5, I3×5, tabla A.5 con n = 10, 15 y 20.
- δ dejó de estar "en el aire": la sección 4 tiene una **regla de precedencia** para fijarla con datos del
  fabricante (tolerancia τ0 ± t → δ = t; valor medido y máximo garantizado → δ = τmáx − τ0; banda de
  aceptación; estabilidad % rms; y solo si no hay nada, 10 fs), con piso δ ≥ 2u si declara incertidumbre.
  La sección 2 tiene casillas para esos cinco datos y el correo a Calmar los pide explícitamente.
- **Reescritura completa del protocolo en lenguaje simple** para la profesora (18 págs.): frases cortas,
  sin historia interna ni referencias al repo, un cuadro "En una frase" en la portada, resumen de una página,
  secciones con títulos directos (¿Qué sabemos?, ¿Qué falta?, ¿Hipótesis?, ¿Réplicas?, ¿Cómo se mide?,
  ¿Cómo se analiza?, ¿Calendario?, ¿Qué aprobar?) y el anexo de fórmulas del caso 2. El generador
  `render_protocolo.py` se reescribió entero (cuerpo de `build`).
- Aclaración de Juan Esteban: el piloto del sábado es **solo 5 réplicas por corriente** (15 trazas en total),
  únicamente para estimar el número de réplicas del experimento real. Se reescribieron las cinco menciones
  (resumen, sección 4, cronograma y lista de aprobación) para que el 15 no se lea como "por corriente".
- Se quitaron del protocolo todas las cantidades de réplicas por día de los días de medición (lun–mié):
  el n por corriente se calcula el sábado por la noche con la curva OC y se reparte por igual entre
  corrientes y días. Solo queda fijo el piloto (5 por corriente, 15 en total). La tabla "Réplicas por día"
  quedó en blanco y la tabla A.5 pasó a ser de apoyo con n = 6, 8, 10, 12, 15 y 20.
- Por decisión de Juan Esteban se asume el autocorrelador como perfecto (no se escribe en el documento): se
  quitaron del protocolo el inventario de vidrio y la estimación del GDD, la calibración del eje de retardo,
  la verificación de linealidad del detector y el diagnóstico por chirp/instrumento. Queda: programa de
  análisis fijo, alineación verificada entre réplicas, barrido fijo, calentamiento y temperatura como limitación.
- Como las mediciones son en días seguidos, Juan Esteban decidió suponer que no habrá desalineaciones: se
  quitó la verificación pico/fondo de la definición de réplica, de los pasos de cada día y de cada réplica,
  de la hoja de registro y de las reglas de descarte. La réplica queda definida por bloquear el haz y
  reiniciar el barrido desde otra posición.
- Se verificó que calmarlaser.com (ya accesible) no tiene sección de soporte, descargas ni acceso
  con contraseña: la hoja de pruebas por corriente no está en la web, viaja con el equipo.

### Pendiente
- [ ] Llevar el protocolo a la asesoría del 24 oct y anotar las observaciones de la profesora.
- [ ] Sáb 24 oct: calibrar el eje de retardo, linealidad del detector, inventario óptico, script congelado;
      **piloto** (15 trazas, 5 por corriente, orden sorteado, cronometradas); por la noche S_piloto por corriente, n por curva OC, sorteo del orden de cada día.
- [ ] Lun 26 – mié 28 oct: sesiones 1–3 (13 trazas/día en orden sorteado); jue 29 de reserva; respaldar
      los archivos crudos en dos sitios.
- [ ] Leer la etiqueta del láser (serie, tasa de repetición, generación) y preguntar por la hoja de
      pruebas de fábrica; si no hay, escribir a sales@calmarlaser.com con el número de serie.
- [ ] Llenar los numerales 1 y 2 del protocolo con la etiqueta y la hoja de pruebas de fábrica
      (buscar en la caja, la memoria del software, la orden de compra o pedirla a Calmar con el
      número de serie); guardar las fotos en `bibliografia/laser-carmel/`.
- [ ] Con esos valores, escribir las hipótesis, los niveles de corriente y el n (siguiente asesoría).
- [ ] Registrar el protocolo en `trabajo-practico/bitacora-trabajo-practico.docx` (Parte I).
- [ ] Commit y push de los cambios de esta sesión y de las anteriores (hay archivos sin confirmar
      desde el 16 oct).

## 2026-10-16 (viernes) — Hoja de datos del láser para la exposición del 17 oct

### Hecho
- `git pull`: sin cambios.
- Juan Esteban identificó el láser: Calmar Laser, Carmel X (etiqueta "Carmel fiber laser
  controller"). Se bajaron las hojas de datos de todas las variantes (X-780, X-1550, X-780/1550,
  X-1030, X-515), el white paper de 2016 y el catálogo 2023 a `bibliografia/laser-carmel/`
  (ignorados por git). El sitio calmarlaser.com daba error 526; se usaron copias de archive.org.
- Resumen y tabla comparativa en `notas/laser-carmel-x-ficha-tecnica.md`; referencias [K1]–[K5]
  en `bibliografia/autocorrelador-intensidad-referencias.txt`.
- **Hallazgo clave:** el fabricante especifica el ancho como **máximo** ("< 90 fs" en 780 nm) y lo
  mide con autocorrelación de segundo armónico suponiendo sech² con factor 0,65 (nota 2 de la
  tabla, igual en todas las variantes). Por eso la hipótesis pasa a ser de una cola
  (H0: μ_τ = 90 fs; HA: μ_τ > 90 fs) y hay que deconvolucionar con la misma forma.
- Presentación regenerada (26 diapositivas): la 7 ya tiene la tabla con la hoja de datos y la
  traza de autocorrelación típica del fabricante (`figuras/fabricante_traza.png`, extraída del
  PDF con `scripts/trabajo-practico/ficha_laser.py`, que `build.sh` ejecuta si el PDF existe);
  la 22, la 23 (hipótesis de una cola) y la 25 se actualizaron en consecuencia. Se asumió la
  variante **X-780**; las cifras de la 1550 están en la nota por si fuera esa.
- `.venv` no tenía matplotlib ni python-pptx en este equipo; se instalaron.
- A pedido de Juan Esteban se quitaron de las diapositivas los recuadros "Pendiente" que
  quedaban (7, 10 y 22) y la fila "Medición de este equipo" de la tabla de la 7. Lo que falta
  averiguar sigue registrado abajo y en `notas/laser-carmel-x-ficha-tecnica.md`.

### Pendiente
- [ ] Leer en la etiqueta del controlador o del cabezal el modelo exacto (CFL-04/-10/-15RFF, doble
      salida RCFF, o X-1550) y la tasa de repetición; si no es 780 nm, cambiar las cifras de las
      diapositivas 7, 22 y 23 en `render_pptx.py` con la tabla de la nota.
- [ ] Preguntar en el laboratorio si el láser vino con hoja de pruebas de fábrica (con fecha) y
      cuántas horas de uso lleva.
- [ ] Revisar la diapositiva 7 abriendo el pptx en PowerPoint (aquí no hay LibreOffice para
      renderizar). El esquema real del montaje (diapositiva 10) sigue sin confirmarse.

## 2026-10-21 (miércoles) — Parte 0 de la guía del tema 6: repaso del diseño 2^k

### Hecho
- A pedido de Juan Esteban, la guía en PDF del tema 6 tiene ahora una **Parte 0, «Antes de
  empezar: el diseño 2^k»** (págs. 3–14, antes de la presentación; la guía pasa a 61 págs.).
  No se proyecta: las diapositivas no cambiaron (siguen siendo 67).
- Apartados: qué es un 2^k y supuestos; variables codificadas ±1 y el cubo; notación
  (mayúsculas, minúsculas, (1), orden estándar, notación binaria); efecto principal e
  interacción con el 2² del proceso químico (sec. 6-2) y su gráfica de interacción;
  construcción de la tabla de signos del 2³; sus cuatro propiedades (balance, ortogonalidad,
  identidad, producto módulo 2) con ejemplos de productos de palabras; contraste → efecto → SS →
  coeficiente con el ej. 6-1 y el atajo (a ± 1)(b ± 1)(c ± 1); conteo de efectos, escasez de
  efectos y jerarquía; una réplica: gráfica normal y Lenth con el ej. 6-2; proyección (tabla
  6-13); tabla puente 2^k → 2^(k−p) (generador, relación de definición, alias, cadenas,
  resolución); autoevaluación de 7 preguntas con respuestas.
- Los datos de los ejemplos 6-1 y 6-2 se recalcularon en Python y reproducen las tablas 6-5 y
  6-12 de Montgomery. El contenido está en `PREVIO` de `scripts/tema-06/contenido.py`.
- Se regeneró el PDF con `build.sh` y se revisaron las páginas nuevas como imagen.

### Pendiente
- [ ] Que Juan Esteban lea la Parte 0 y diga si falta algo (p. ej. el algoritmo de Yates, que
      Montgomery solo menciona, o puntos centrales).

## 2026-10-15 (jueves) — Trabajo práctico: referencias y estructura de la exposición del 17 oct

### Hecho
- Tema del trabajo práctico: autocorrelador de intensidad para medir anchos de pulso. El sábado
  17 oct se expone el conocimiento no estadístico (física del experimento y factores que cambian
  el ancho medido).
- `bibliografia/autocorrelador-intensidad-referencias.txt`: 58 referencias con DOI verificado en
  Crossref, más un mapa preliminar de factores.
- `trabajo-practico/estructura-exposicion-no-estadistica.md`: estructura de 22 diapositivas en
  seis bloques, títulos en forma de pregunta, con referencias, figuras por preparar y reparto
  propuesto entre los dos expositores.

### Pendiente
- [ ] Conseguir los libros de la sección A de las referencias (Diels–Rudolph primero).
- [ ] Completar los datos del montaje marcados con ⚠ en la estructura (láser, detector,
      geometría, barrido, ópticas, espectrómetro, parámetros variables).
- [ ] Armar las diapositivas y las figuras; registrar el tema en la bitácora del .docx.

### Hecho (continuación)
- Se creó `bibliografia/papers/` con seis PDF (Diels–Rudolph, Sala, Chung–Weiner, Ratner,
  Donnelly–Grossman, Monmayrant). `.gitignore` ahora excluye `bibliografia/**/*.pdf`.
- **Enfoque decidido:** el trabajo práctico es un diseño de comparación simple, técnica de
  intensidad frente al patrón (datos del fabricante), para calibrar y diagnosticar el láser. Los
  factores que cambian el ancho se exponen completos, pero se fijan; estudiarlos es trabajo futuro.
- Se reestructuró la exposición (25 diapositivas) hacia ese argumento y se verificaron las cifras
  contra los PDF, con página. Corrección: Δν·τₚ de la lorentziana es 0,2206 (Sala, tabla II), no
  0,142; el factor 2,0 de la lorentziana no está en Diels–Rudolph, solo en Sala.

### Pendiente (continuación)
- [ ] Conseguir la ficha técnica del láser (ancho nominal, cómo lo midió el fabricante).
- [ ] Confirmar en Haus (1975) que el absorbedor saturable rápido da pulsos sech².

### Hecho (presentación)
- Se generó la presentación de la exposición del 17 oct (26 diapositivas):
  `trabajo-practico/exposicion-17-oct/Autocorrelador_Fundamentos_y_Calibracion.pptx`. Se
  regenera con `scripts/trabajo-practico/build.sh` (figuras simuladas en `figuras.py`, diapositivas
  en `render_pptx.py`). Fuente: Bahnschrift (Windows 10/11), ecuaciones en Cambria Math. Notas del
  orador con la explicación y las páginas de cada fuente. Revisada exportando desde PowerPoint.
- Se recreó `.venv` (python-pptx, matplotlib, numpy, scipy, pymupdf).

### Pendiente (presentación)
- [ ] Llenar la diapositiva 7 (ficha técnica del láser) y los recuadros "Pendiente" de las
      diapositivas 10 (esquema real) y 22 (valores del patrón y n).

## 2026-10-13 (martes) — Notación del 2^k en la exposición del tema 6

### Hecho
- Se hizo `git pull`: Sebastián subió `bibliografia/autocorrelador-intensidad-referencias.txt`.
- Al leer la guía, Juan Esteban notó que la diapositiva "La fracción un medio" usa la tabla de
  signos del 2³ y las etiquetas (1), a, b, ab… sin explicarlas. Se agregaron dos diapositivas al
  inicio de la sección 3 (ahora son las 13 y 14; la presentación queda en 67):
  - "¿Cómo se lee la tabla de un factorial 2^k?": columnas en mayúsculas (factores y efectos),
    filas en minúsculas (combinaciones de tratamientos), letra presente = nivel alto, (1) = todo
    bajo, orden estándar (Yates), la minúscula también denota la respuesta observada, la I se
    reserva para la identidad (fuente: Montgomery, cap. 6, secs. 6-2 a 6-4, págs. 218–240).
  - "¿Cómo se completa la tabla de signos del 2^k?": columnas de interacción como producto de
    signos, columna I, balance N/2, producto de columnas y letra² = I, ortogonalidad y contraste.
- Se regeneraron el PPTX y el PDF con `scripts/tema-06/build.sh` y se revisaron las dos
  diapositivas nuevas exportadas desde PowerPoint y las páginas 10–11 de la guía.

### Pendiente
- [ ] Seguir leyendo la guía y anotar qué más falta explicar (la exposición asumía conocida la
      maquinaria del 2^k del tema anterior; conviene revisar también Yates y la gráfica normal).
- [ ] Hacer commit y push de los cambios para que Sebastián los vea.

## 2026-10-11 (domingo) — Corroboración de la exposición del tema 6 contra Montgomery

### Hecho
- Se leyó de nuevo, página por página sobre el escaneo, el capítulo 8 completo (págs. 303–350;
  las 351–362 son problemas) y las págs. 242–243 y 254–255 del cap. 6 (procedimiento de
  análisis, tabla ANOVA del 2^k y método de Lenth), y se cotejó cada diapositiva y cada apartado
  de la guía (47 págs.). Toda la teoría, las definiciones, los generadores, las relaciones de
  definición, las cadenas de alias, las tablas 8-13, 8-14 y 8-29, los renglones de Plackett-Burman
  y las citas al libro coinciden con el texto.
- Se recalcularon desde los datos del libro todas las cifras de los cuatro ejemplos (efectos,
  contrastes, SS, ANOVA, F y p, R², R² ajustado y predicho, Lenth, Anderson-Darling, F* de
  dispersión, Bartlett, fracción alterna y doblez). Todo coincide con la guía y con el libro.
  Se confirman las tres erratas del libro ya anotadas (tabla 8-14, ejemplo 8-7, tabla 8-6).
- Correcciones hechas: (1) la guía decía que el principio de jerarquía no está en Montgomery;
  sí lo nombra en el ejemplo 8-6 (pág. 335), se corrigió en `contenido.py`; (2) la salida de
  Minitab de la pág. 45 de la guía salía recortada por la derecha (sin la columna Valor p ni el
  R² predicho) porque el bloque de texto fijo no cabía en media página; `render_guia.py` ahora
  apila esos bloques a todo el ancho. Se regeneraron el pptx y el PDF.
- `build.sh` ahora genera el PDF con Chrome sin abrirlo (ruta de Windows desde WSL) y usa el
  entorno `.venv` (pymupdf, python-pptx, numpy, scipy; ignorado por git).

### Pendiente
- Los mismos pendientes de la sesión del 3 de octubre (Minitab real, paper del caso, caso en la
  presentación, Gutiérrez–De la Vara, envío el 30 oct).

## 2026-10-03 (sábado) — Clase 6: bloques, latinos y grecolatinos; preparación del tema 6

### Hecho
- Se leyó completo el libro de Montgomery (2.ª ed. en español, escaneo sin capa de texto) y se
  dejó una ficha técnica por capítulo en `notas/montgomery/` (índice en su `README.md`). La
  ficha del capítulo 8 incluye la Tabla XII de alias del apéndice.
- Al escaneo le faltan diez páginas del libro: 136–137, 400–401, 576–577 y 628–631. El detalle
  de qué se perdió está en `notas/montgomery/README.md`. Los capítulos 6, 7 y 8 están completos.
- Se transcribió el contenido de las diapositivas de la profesora de los temas 2 (un solo
  factor) y 3 (bloques, latinos y grecolatinos) en `notas/clases/`, con su estructura didáctica.
- Se construyó la exposición del tema 6 en `exposicion-tema-06/`: presentación (65
  diapositivas) y guía de estudio en PDF (45 páginas). Ambas se generan desde
  `scripts/tema-06/contenido.py`. Los cuatro ejemplos son de Montgomery (8-1, 8-2, 8-4 y 8-7,
  más la fracción alterna del 8-3) y todas las cifras se recalcularon desde los datos.
- Se buscaron artículos de acceso abierto que usan factoriales fraccionados para el caso del
  informe: 20 referencias con DOI en `bibliografia/papers-factoriales-fraccionados.txt`.
- Se contrastó toda la presentación y la guía contra las páginas del libro (caps. 3, 6 y 8) y
  la parte de Minitab contra la documentación de soporte de Minitab en español. No se encontró
  ningún error de cifras, tablas, generadores ni alias. Se corrigieron imprecisiones de redacción
  (definiciones de generador y palabra, proyección, hipótesis por cadena, alcance del doblez,
  Plackett-Burman, supuestos) y términos de Minitab ("Plegar diseño", "Normales (absolutos)",
  "Gráfica de cubo", "R-cuadrado"). La guía indica ahora qué no proviene del libro: las ANOVA de
  los ejemplos 1 y 3, Lenth en el ejemplo 2, Anderson-Darling, Durbin-Watson y Bartlett.
- Erratas del libro detectadas: la tabla 8-14 imprime el 2^(7−3) como resolución III (es IV);
  el ejemplo 8-7 imprime −1.53 donde los datos dan −1.13; la tabla 8-6 intercambia los nombres
  de los factores B y C del ejemplo 8-2.
- Confirmados contra el libro: los nombres de los factores del ejemplo 1 (pág. 246) y el año de
  la edición (© 2004, Limusa).

### Pendiente
- [ ] Correr el ejemplo 1 en Minitab, comparar con la salida de la diapositiva 60 y reemplazar
      las tablas dibujadas por capturas reales. Las rutas de menú y los nombres de opciones ya
      se cotejaron con la documentación de Minitab, pero no en el programa (no estaba instalado
      en el equipo donde se armó la presentación).
- [ ] Elegir el paper del caso entre los candidatos, leer el texto completo y confirmar diseño,
      ANOVA y supuestos. Enviarlo a los compañeros a más tardar el miércoles 28 oct 2026.
- [ ] Agregar el caso a la presentación (las reglas piden que la exposición lo incluya).
- [ ] Consultar Gutiérrez–De la Vara, cap. 8: la presentación solo usa Montgomery.
- [ ] Decidir si se suben al repo las fotos de las diapositivas de la profesora
      (`notas/Diseño de un solo factor/` y `notas/Diseño por bloques Latino y grecolatino/`);
      por ahora están solo en local.
- [ ] Enviar el ppt al correo de la materia el viernes 30 oct 2026.

## 2026-09-26 (sábado) — Clase 5: Diseños de un Solo Factor

### Hecho
- Se revisaron las reglas del curso directamente en `DOE - Generalidades.pdf` y
  `DOE - Programa Calendario.pdf`.
- Aclaración: el trabajo práctico **no tiene un informe aparte** sobre aspectos no estadísticos.
  Solo tiene dos entregas con nota, ambas el 12 dic 2026: informe (doc, ICONTEC, 15%) y
  exposición (ppt, 20%). Lo no estadístico (planteamiento con referencias, ejecución detallada,
  dificultades) va **dentro** del informe final. Los hitos "Elegir tema" (26 sep) y "Definir
  problema" (17 oct) no tienen formato ni nota asignados en los documentos del curso.
- Se creó `trabajo-practico/bitacora-trabajo-practico.docx`: bitácora (sesiones, corridas,
  materiales) + borrador del informe final con el contenido mínimo exigido, formato ICONTEC.
- Los PDF de `bibliografia/` quedan fuera del repo (`.gitignore`) por derechos de autor.
  Localmente están: Montgomery, Gutiérrez–De la Vara y Atkinson (1993).
- Se creó `notas/tema-06-factoriales-fraccionados.md` para acumular lo que se lea del tema 6.

### Pendiente
- [ ] Agregar a Sebastián como colaborador del repo (GitHub → Settings → Collaborators).
- [ ] Compartir con Sebastián los PDF de bibliografía por fuera del repo (Drive, etc.).
- [ ] **Elegir el tema del trabajo práctico** (vence hoy, 26 sep) y registrarlo en la bitácora.
- [ ] Confirmar con la profesora si "Elegir tema" / "Definir problema" requieren algo escrito.
- [ ] Confirmar la ciudad en la portada del .docx (se puso Medellín, por el aula M8B).
- [ ] Empezar la lectura del tema 6 (Montgomery cap. 8, Gutiérrez–De la Vara cap. 8).
- [ ] Buscar el paper del caso del tema 6 (enviarlo a los compañeros a más tardar el 28 oct).
