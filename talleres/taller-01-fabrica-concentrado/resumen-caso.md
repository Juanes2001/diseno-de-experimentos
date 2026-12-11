# Taller — Fábrica de Concentrado para Animales (resumen del caso)

Resumen para agentes futuros: con este archivo basta para entender el caso sin releer el PDF.

- **Fuente:** `talleres/Fábrica de Concentrado para Animales 2026.pdf` (18 págs.). Caso académico de
  X. Tort-Martorell, P. Grima y L. Marco, actualizado por A. Correa Espinal y F. Gutiérrez Rôa (UNAL, 2026).
- **Simulador:** `talleres/Fabrica de Concentrado para Animales 2026.xls` (Excel 97-2003 con macros VBA).
- **Recibido:** sáb 21 nov 2026. **Entrega:** según el correo de la profesora, **hasta la medianoche del lunes
  7 dic 2026** a doe_unal@yahoo.com (el calendario de las generalidades decía 5 dic; manda el correo).
  Se puede hacer solo o en pareja.
- **Contenido mínimo del informe** (`notas/generalidades-del-curso.md`, §5): planteamiento del problema,
  justificación del diseño, plan experimental, análisis e interpretación, conclusiones y recomendaciones.
  Por las convenciones del repo también van la validación de supuestos y los resultados literales (ANOVA, p-valores, efectos).

## 1. Antecedentes (pág. 2)

La empresa **FATDOG S.A.** produce concentrado para animales desde 1991. Su producto estrella es la comida
para perros **«Nyam-Guau»**, cuyas ventas se estancaron. Marketing detecta dos quejas:

1. Los sacos tienen el peso correcto, pero se ven **demasiado llenos o demasiado vacíos**, y eso genera desconfianza.
2. Un porcentaje pequeño pero significativo de perros **rechaza** el producto.

La dirección contrata a un consultor en métodos estadísticos de calidad para encontrar las causas y las soluciones.

## 2. El proceso (págs. 3–4, Figura 1)

Siete etapas: (1) **ingredientes**: selección, tipos de harina y % de grasa añadida; (2) **triturado** de
harinas y almacenamiento en silos; (3) **mezclado**; (4) **acondicionado**: en un *Wet Mixer* se añade vapor
y agua, hasta unos 85 °C y 28 % de humedad; (5) **extrusionado**: un tornillo sin fin cocina y presuriza la
pasta, y a la salida del plato de restricción la pasta pasa a presión atmosférica, **se expande (cambia la
densidad)** y unas cuchillas la cortan; (6) **secado** con aire caliente hasta ≤ 10 % de humedad, para evitar
mohos, y revestimiento que da aspecto y olor; (7) **envasado** en sacos y almacenaje.

## 3. Estudio previo (págs. 5–7)

El equipo de trabajo (director de calidad, director de producción, dos encargados de extrusión y el asesor)
sospecha que la causa es la **densidad del concentrado y, sobre todo, su variabilidad**. Hicieron un estudio
de un mes: **300 muestras, 10 por día**. Figura 2, estadística descriptiva de Minitab, variable DENSIDAD:

| Estadístico | Valor | Estadístico | Valor |
|---|---|---|---|
| N | 300 | Mínimo | 298,411 |
| Media | 470,129 | Q1 | 419,943 |
| Desv. estándar | 68,819 | Mediana | 466,438 |
| Varianza | 4736,06 | Q3 | 517,788 |
| Asimetría | 0,164962 | Máximo | 653,561 |
| Curtosis | −0,16 | Anderson-Darling A² | 0,335 (p = 0,506) |
| IC 95 % μ | 462,310 – 477,948 | IC 95 % σ | 63,718 – 74,815 |
| IC 95 % mediana | 458,389 – 476,605 | | |

Interpretación del caso: un saco de **alta densidad se ve semivacío** y uno de **baja densidad se ve muy
lleno**. A los perros no les gusta el concentrado ni muy duro (densidad alta) ni muy blando (densidad baja),
y existe una densidad óptima. Conclusión: hay que **reducir la variabilidad de la densidad**.

**Diagrama causa-efecto** (Figura 3, efecto = DENSIDAD):
- *Extruder:* apertura del plato, caudal, presión, limpieza, lubricación.
- *Ingredientes:* origen, dimensión de partículas, tipo, grasas (% añadido), humedad, harinas (% almidón), proteínas.
- *Método:* secado (temperatura, tiempo), mano de obra (instrucciones), empaquetado.
- *Cocción:* humedad, temperatura de refrigeración, grado de gelatinización, temperatura de entrada.

## 4. El problema (págs. 8–9)

El equipo seleccionó seis variables:

| Factor | Variable | Posibilidades (Tabla 1) | Dif. mínima / máxima entre niveles |
|---|---|---|---|
| A | % de grasa añadida a las harinas | continuo, 0 % a 5 % | 0,2 / 2 |
| B | Caudal de alimentación | **solo 40 o 60 rpm** | — |
| C | Apertura del plato de restricción | continuo, 50 % a 100 % | 5 / 20 |
| D | Temperatura de la mezcla a la entrada del extruder | continuo, 70 °C a 90 °C | 5 / 10 |
| E | Caudal de agua añadida en el acondicionamiento | continuo, 200 a 400 l/min | 20 / 100 |
| T | % de almidón en las harinas | **bajo (55–65 %) o alto (65–75 %)**, codificado −1 / +1 | — |

- A–E son **controlables** en la línea de producción.
- **T es un factor de ruido**: depende de la partida, del origen y del proveedor de la harina, y no se
  controla en producción. En el simulador sí se puede fijar, así que se puede estudiar a propósito.
- «Dif. mínima» es la separación mínima entre niveles para que el efecto sea apreciable. «Dif. máxima» es la
  separación más grande con la que todavía se puede suponer **linealidad**. Esto limita la distancia entre los
  niveles −1 y +1 de cada factor continuo; por ejemplo, para A no conviene separar los niveles más de 2 puntos porcentuales.

**Tarea (pág. 9):** encontrar las condiciones de los factores que **minimizan la variabilidad de la densidad**
y la **mantienen centrada en su valor nominal**. Es un problema de **diseño robusto (parámetro)**: buscar
niveles de A–E que hagan la densidad insensible a T y que dejen la media en el objetivo.

## 5. Información complementaria (pág. 10)

- **Máximo 40 experimentos en total**, por el costo y para no interferir con la producción.
- Condiciones actuales: A = 2 %, B = 60 rpm, C = 80 %, D = 85 °C, E = 250 l/min, T no controlado. Con ellas,
  media = **470,13 g/dm³** y desviación estándar = **68,82**.
- **Densidad óptima: 460 g/dm³, con tolerancia de ±20 g/dm³** (de 440 a 480).

## 6. Procedimiento operacional sugerido (pág. 11) = lo que pide el taller

1. Decidir la **estrategia**, teniendo en cuenta el límite de 40 corridas, y el **tipo de diseño de la primera
   tanda** de experimentos. Lo natural es hacerlo de forma secuencial: tamizado con un fraccionado y después confirmación o refinamiento.
2. Especificar los **niveles** de cada variable, respetando las diferencias mínima y máxima de la Tabla 1.
3. Plantear la **matriz de diseño**.
4. **Correr el experimento en el simulador.**
5. **Analizar los resultados y verificar los supuestos.**

Temas del curso relacionados: fraccionados 2^(k−p) (tema 6; `notas/montgomery/cap-08-…`,
`notas/gutierrez-de-la-vara/cap-08-…`), 2^k con efectos de dispersión y puntos centrales
(`notas/montgomery/cap-06-factorial-2k.md`), diseño robusto con arreglos interno y externo, o el enfoque de
superficie de respuesta con factor de ruido (`notas/montgomery/cap-11b-mezclas-evop-diseno-robusto.md`), y
superficies de respuesta (`cap-11a`).

## 7. El simulador (págs. 12–18 del PDF y revisión del archivo)

- Está hecho en VBA dentro de Excel. Tiene tres hojas: **Bienvenido!**, **Experimento** y **Resultados**.
  Necesita los complementos «Herramientas para análisis» y «Herramientas para análisis – VBA» (el archivo
  referencia `ATPVBAEN.XLAM`).
- Pasos: abrir el archivo → habilitar macros → habilitar los complementos → en *Bienvenido!* elegir la versión
  de Excel → «Comenzar» → en *Experimento* fijar los factores con barras de desplazamiento (A, C, D, E) y
  botones de opción (B: 40/60 rpm; T: (55-65)% / (65-75)%) → «Experimentar» muestra Y → «Almacenar» la guarda
  en *Resultados* o «Nuevo» la descarta. Si falta un factor aparece «Faltan datos».
- **Solo se pueden almacenar 40 resultados.** El PDF dice que «Experimentar» solo está disponible para nuevas
  corridas; cómo trata el simulador las réplicas de una misma combinación no se ha probado.
- Paso de las barras verificado por el equipo el 26 nov 2026: A = 0,1; C = 1; D = 1; E = 2. B y T son botones de opción. Los límites de las barras no se han verificado aparte.
- *Resultados* lista EXP, A, B, C, D, E, T, Y en el orden de captura, para copiarlos a Minitab.
- **Correo de la profesora:** habilitar macros; habilitar los dos complementos (Archivo > Opciones >
  Complementos > Administrar: Complementos de Excel > Ir > marcar ambos > Aceptar); elegir la versión de Excel
  instalada (Archivo > Cuenta > Información del producto). **Con Microsoft 365, elegir «Microsoft Excel 2010®»**
  en el simulador.
- Verificado el 24 nov 2026: este equipo tiene **Office Professional Plus 2021** (`ProPlus2021Volume`,
  16.0.14334), no 365. El simulador no ofrece 2021; está elegida la opción 3 (Excel 2010). El correo recomienda
  2010 para 365, así que para 2021 es una elección por analogía.
- El simulador abierto en Excel de Windows se puede leer desde WSL con PowerShell/COM
  (`powershell.exe -EncodedCommand`, `GetActiveObject('Excel.Application')`). Los botones no se han probado
  por esa vía. Tampoco se ha probado en LibreOffice.
- **Regla de trabajo:** las hojas de cálculo del archivo son legibles, pero el diseño y las conclusiones deben
  salir **solo de las corridas simuladas**, como en un experimento real. No usar fórmulas internas del archivo
  para decidir factores, niveles ni modelos. El proyecto VBA tiene contraseña: no intentar abrirlo.
