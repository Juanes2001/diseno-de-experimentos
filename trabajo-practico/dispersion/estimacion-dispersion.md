# Estimación de la dispersión en el autocorrelador de intensidad

Trabajo práctico: autocorrelador de intensidad con el láser Calmar Carmel CFL-05RFF (780 nm).
Fecha de la nota: 9 de diciembre de 2026.

## 1. Propósito y alcance

Esta nota es una **estimación por cálculo, no una medición**. Queremos saber cuánta dispersión de velocidad de
grupo (GDD, en fs²) acumula el pulso en cada brazo del autocorrelador hasta que los dos haces se recombinan en el
cristal no lineal, y qué ancho de pulso estaría midiendo realmente el montaje con esa dispersión.

Distinguimos tres tipos de información y los rotulamos así en toda la nota:

- **Dato de catálogo:** lo que publica el fabricante (consultado el 9 dic 2026).
- **Cálculo:** lo que sale de las ecuaciones de Sellmeier y de la propagación numérica del pulso.
- **Supuesto:** lo que fijamos nosotros porque no hay dato (por ejemplo, el GDD de los espejos).

Todas las cifras salen de `trabajo-practico/dispersion/estimacion_dispersion.json`, generado por
`scripts/trabajo-practico/estima_dispersion.py`. Se redondea solo al presentar (GDD a 1 fs², anchos a 0,1 fs).

## 2. Elementos del montaje y qué se sabe de cada uno

Montaje descrito por Juan Esteban: el haz sale del láser, pasa por 2 espejos “de visible” sin dividirse, entra al
divisor de haz 50:50 y se separa en dos brazos: uno con 2 espejos “de infrarrojo” y otro con 3 del mismo tipo; los
dos haces se recombinan en el cristal. Las referencias son BB1-E03 y PF10-03-P01 (no se sabía cuál era cuál), el
divisor BS014 y el cristal BBO de EKSMA Optics de 6×6×1 mm, tipo I, θ = 29°, φ = 90°.

**Identificación de los espejos (conclusión nuestra, a partir de la descripción de catálogo).** El PF10-03-P01 es
plata protegida (Thorlabs, sustrato de sílice fundida de 6 mm, capa de SiO2 de ≈ 100 nm, R > 97 % de 450 nm a
2 µm): refleja todo el visible, así que corresponde a los 2 espejos de entrada. El BB1-E03 es dieléctrico de banda
ancha de 750 a 1100 nm (sustrato de sílice fundida): corresponde a los 2 y 3 espejos de los brazos. Juan Esteban
debe confirmarlo mirando el grabado en el borde o en el reverso de cada espejo.

| Elemento | Referencia | Qué es | Dato de dispersión disponible | Fuente |
|---|---|---|---|---|
| 2 espejos de entrada | PF10-03-P01 | Plata protegida | Thorlabs no publica GDD; dice “these mirrors are well suited for use with femtosecond pulsed lasers”. Referencia de orden de magnitud (no verificado: salió de un resultado de búsqueda, no de la página leída): la plata “ultrafast-enhanced” de Thorlabs (otro recubrimiento, sufijo -AG) se especifica con \|GDD\| < 20 fs² (s) y < 30 fs² (p) | thorlabs.com/protected-silver-mirrors?pn=PF10-03-P01 |
| 2 espejos (brazo corto) y 3 espejos (brazo largo) | BB1-E03 | Dieléctrico de banda ancha 750–1100 nm | Thorlabs no publica GDD y dice textualmente: “Please note that these mirrors are not suitable for ultrafast applications; see our low GDD ultrafast mirrors for picosecond and femtosecond pulsed lasers.” | thorlabs.com/fused-silica-broadband-dielectric-mirrors?pn=BB1-E03 |
| Divisor de haz | BS014 | “50:50 Non-Polarizing Beamsplitter Cube, 700 - 1100 nm, 1"”, cubo de 25,4 mm | No publica GDD. El material N-BK7 se leyó en la página de la familia hermana de 1100–1600 nm (misma serie de cubos), no en la del BS014 | thorlabs.com/item/BS014 |
| Cristal | BBO, EKSMA Optics, 6×6×1 mm | SHG tipo I, θ = 29°, φ = 90° | EKSMA lista el corte θ = 29,2°, φ = 90° para SHG tipo I de 800 nm. Recomienda como longitud de interacción cuasiestática 1,0 mm para 200 fs, 0,5 mm para 100 fs y 0,26 mm para 50 fs (no verificado en el PDF: dato tomado de un resultado de búsqueda) | eksmaoptics.com/out/media/EKSMA_Optics_Ultrathin_Nonlinear_Crystals.pdf |
| Lente de enfoque (**supuesto**, referencia por confirmar) | LA1131-B (Thorlabs) | Plano-convexa de N-BK7, Ø 1", f = 50 mm, antirreflejo 650–1050 nm | Dato de catálogo: espesor central 5,3 mm, espesor de borde 2,0 mm, focal 49,8 mm, radio 25,8 mm. Thorlabs no publica GDD de la lente; lo calculamos como GVD del N-BK7 × espesor (cálculo) | thorlabs.com/n-bk7-plano-convex-lenses-ar-coating-650---1050-nm?pn=LA1131-B |
| Aire y otros vidrios | Sin identificar | Sin datos | Longitudes en aire y otros vidrios (filtros, ventanas) desconocidos | Por confirmar |

**Lente supuesta (decisión nuestra).** No sabemos qué lente hay en el montaje; por indicación de Juan Esteban
suponemos una lente para infrarrojo y elegimos la LA1131-B. Es la más gruesa de la serie de Ø 1" usual para enfocar en
el cristal, de modo que su espesor central es una cota superior: los haces de un autocorrelador no colineal pasan
fuera del centro, donde hay menos vidrio. Alternativas de la misma serie (dato de catálogo, leído el 9 dic 2026):

| Referencia | Focal (mm) | Radio (mm) | Espesor central (mm) | Espesor de borde (mm) |
|---|---|---|---|---|
| LA1131-B | 49,8 | 25,8 | 5,3 | 2,0 |
| LA1608-B | 74,8 | 38,6 | 4,1 | 2,0 |
| LA1509-B | 99,7 | 51,5 | 3,6 | 2,0 |

Como los espejos no tienen GDD publicado, entran al cálculo como **escenarios** (supuestos nuestros, no datos):
0 fs²; +5 fs² (plata) y +30 fs² (BB1-E03) por reflexión; y ±300 fs² por reflexión para el BB1-E03, porque 780 nm
queda a 30 nm del borde de la banda de 750 nm, donde un dieléctrico de banda ancha puede oscilar.

## 3. Método

Para cada material de longitud L, el GDD se obtiene de la dispersión de velocidad de grupo (GVD) a 780 nm:

    GDD = GVD · L,    TOD = TOD_específico · L

La GVD y el TOD de cada material se calculan con su ecuación de Sellmeier, derivando numéricamente la fase
k(ω) = n(ω)·ω/c respecto de ω: N-BK7 (Schott), sílice fundida (Malitson, 1965), BBO (Eimerl et al., 1987) y aire
(Edlén actualizada por Birch y Downs, 1993; aire seco estándar, 15 °C y 101 325 Pa). Se comprobaron a 800 nm contra valores de tabla.

Como orientación (y solo como orientación), un pulso gaussiano limitado por transformada de ancho τ0 que acumula
un GDD sale con el ancho

    τ = τ0 · sqrt(1 + (4 ln2 · GDD / τ0²)²)

El cálculo de esta nota **no usa esa fórmula**: es numérico, con pulso sech². Se parte de un pulso sech² limitado
por transformada con el ancho de la hoja de fábrica (107 / 76 / 54 fs a 5 / 6 / 7 A), se propaga por FFT aplicando
el GDD y el TOD acumulados, se calcula la autocorrelación de intensidad no colineal y se toma el ancho aparente
como el FWHM de la traza multiplicado por 0,648 (factor sech²; en el JSON, 0,6482). Además se aplica el filtro del
segundo armónico por desajuste de velocidades de grupo (GVM) en 1 mm de BBO, sinc(GVM·L·Ω/2). Para los dos
brazos se calcula el GDD de cada uno; el cristal se cuenta hasta la mitad (0,5 mm).

**Geometría.** Juan Esteban confirmó el 9 dic 2026 que cada haz atraviesa el cubo BS014 una sola vez y que los
haces se recombinan fuera del cubo, en el cristal no lineal. Sigue sin conocerse la lente real (en la sección 7 suponemos la LA1131-B) y no se conocen las longitudes en aire. Los seis escenarios (A–F) cubren un paso o dos pasos por el cubo; lente de 0 o
3 mm de N-BK7; 1 m de aire; y distintos GDD de los espejos. Los escenarios de dos pasos (C y D) quedan en las
tablas pero están **descartados: la geometría real es de un paso**.

Valores medidos que se comparan (`trabajo-practico/informe-final/analisis_medicion.json`, ajuste sech²):
213,05 / 157,38 / 151,01 fs a 5 / 6 / 7 A. Para el ajuste gaussiano: 237,15 / 175,69 / 169,34 fs.

> **Advertencia:** queda por comprobar qué valor de 6 A trae el docx del informe final (152,26 o 157,38). El
> 152,26 venía de una bitácora anterior; el JSON actual del análisis da 157,38 y es el que usa esta nota.

## 4. Propiedades de los materiales a 780 nm (cálculo)

| Material | n | n_g | GVD (fs²/mm) | TOD (fs³/mm) |
|---|---|---|---|---|
| N-BK7 | 1,51118 | 1,52748 | 46,572 | 31,519 |
| Sílice fundida | 1,45367 | 1,46781 | 37,802 | 26,862 |
| BBO ordinario | 1,66117 | 1,68588 | 77,838 | 50,212 |
| Aire | 1,00028 | 1,00028 | 0,022 | 0,010 |

Comprobación a 800 nm contra valores de tabla: N-BK7 44,65 fs²/mm, sílice fundida
36,16 fs²/mm, BBO ordinario 74,80 fs²/mm, aire 21,3 fs²/m.

Resultados parciales (cálculo):

- GDD del cubo BS014 (25,4 mm de N-BK7) por paso: 1183 fs².
- GDD de 1 m de aire: 22 fs².
- GDD del BBO hasta la mitad (0,5 mm): 39 fs².

Datos del BBO (cálculo):

| Magnitud | Valor |
|---|---|
| Ángulo de ajuste de fase a 780 nm | 29,94° |
| Ángulo de ajuste de fase a 800 nm | 29,18° |
| Ángulo de corte del cristal | 29,0° |
| Giro externo necesario | 1,6° |
| n_g a 780 nm (o) | 1,68588 |
| n_g a 390 nm (e) | 1,74797 |
| GVM entre 780 nm (o) y 390 nm (e) | 207,1 fs/mm |
| GVD a 780 nm (o) | 77,8 fs²/mm |

## 5. Presupuesto de GDD por brazo (cálculo con supuestos de espejos y geometría)

Cada tabla da las partes de cada brazo hasta el cristal, en fs². “Brazo de 2” lleva 2 espejos BB1-E03 y “brazo de 3”
lleva 3. Los GDD de los espejos son supuestos del escenario, no datos.

### Escenario A. Base: un paso por el cubo, espejos sin dispersión

| Parte | Brazo de 2 (fs²) | Brazo de 3 (fs²) |
|---|---|---|
| 2 espejos de plata PF10-03-P01 | 0 | 0 |
| cubo BS014, 1 paso(s) de 25,4 mm de N-BK7 | 1183 | 1183 |
| 2 espejos BB1-E03 / 3 espejos BB1-E03 | 0 | 0 |
| lente, 0 mm de N-BK7 | 0 | 0 |
| aire, 1 m | 22 | 22 |
| BBO, hasta la mitad (0,5 mm) | 39 | 39 |
| **GDD total** | **1244** | **1244** |

Diferencia entre brazos (3 menos 2): 0 fs². TOD: 801 fs³.

### Escenario B. Un paso por el cubo, lente de 3 mm, espejos +5 y +30 fs²

| Parte | Brazo de 2 (fs²) | Brazo de 3 (fs²) |
|---|---|---|
| 2 espejos de plata PF10-03-P01 | 10 | 10 |
| cubo BS014, 1 paso(s) de 25,4 mm de N-BK7 | 1183 | 1183 |
| 2 espejos BB1-E03 / 3 espejos BB1-E03 | 60 | 90 |
| lente, 3 mm de N-BK7 | 140 | 140 |
| aire, 1 m | 22 | 22 |
| BBO, hasta la mitad (0,5 mm) | 39 | 39 |
| **GDD total** | **1453** | **1483** |

Diferencia entre brazos (3 menos 2): 30 fs². TOD: 895 fs³.

### Escenario C. Dos pasos por el cubo (recombinación en el mismo cubo), espejos sin dispersión (descartado: la geometría real es de un paso)

| Parte | Brazo de 2 (fs²) | Brazo de 3 (fs²) |
|---|---|---|
| 2 espejos de plata PF10-03-P01 | 0 | 0 |
| cubo BS014, 2 paso(s) de 25,4 mm de N-BK7 | 2366 | 2366 |
| 2 espejos BB1-E03 / 3 espejos BB1-E03 | 0 | 0 |
| lente, 0 mm de N-BK7 | 0 | 0 |
| aire, 1 m | 22 | 22 |
| BBO, hasta la mitad (0,5 mm) | 39 | 39 |
| **GDD total** | **2427** | **2427** |

Diferencia entre brazos (3 menos 2): 0 fs². TOD: 1601 fs³.

### Escenario D. Dos pasos por el cubo, lente de 3 mm, espejos +5 y +30 fs² (descartado: la geometría real es de un paso)

| Parte | Brazo de 2 (fs²) | Brazo de 3 (fs²) |
|---|---|---|
| 2 espejos de plata PF10-03-P01 | 10 | 10 |
| cubo BS014, 2 paso(s) de 25,4 mm de N-BK7 | 2366 | 2366 |
| 2 espejos BB1-E03 / 3 espejos BB1-E03 | 60 | 90 |
| lente, 3 mm de N-BK7 | 140 | 140 |
| aire, 1 m | 22 | 22 |
| BBO, hasta la mitad (0,5 mm) | 39 | 39 |
| **GDD total** | **2636** | **2666** |

Diferencia entre brazos (3 menos 2): 30 fs². TOD: 1696 fs³.

### Escenario E. Un paso, espejos BB1-E03 con +300 fs² cada uno (borde de banda)

| Parte | Brazo de 2 (fs²) | Brazo de 3 (fs²) |
|---|---|---|
| 2 espejos de plata PF10-03-P01 | 10 | 10 |
| cubo BS014, 1 paso(s) de 25,4 mm de N-BK7 | 1183 | 1183 |
| 2 espejos BB1-E03 / 3 espejos BB1-E03 | 600 | 900 |
| lente, 3 mm de N-BK7 | 140 | 140 |
| aire, 1 m | 22 | 22 |
| BBO, hasta la mitad (0,5 mm) | 39 | 39 |
| **GDD total** | **1993** | **2293** |

Diferencia entre brazos (3 menos 2): 300 fs². TOD: 895 fs³.

### Escenario F. Un paso, espejos BB1-E03 con −300 fs² cada uno (borde de banda)

| Parte | Brazo de 2 (fs²) | Brazo de 3 (fs²) |
|---|---|---|
| 2 espejos de plata PF10-03-P01 | 10 | 10 |
| cubo BS014, 1 paso(s) de 25,4 mm de N-BK7 | 1183 | 1183 |
| 2 espejos BB1-E03 / 3 espejos BB1-E03 | −600 | −900 |
| lente, 3 mm de N-BK7 | 140 | 140 |
| aire, 1 m | 22 | 22 |
| BBO, hasta la mitad (0,5 mm) | 39 | 39 |
| **GDD total** | **793** | **493** |

Diferencia entre brazos (3 menos 2): −300 fs². TOD: 895 fs³.

## 6. Qué estaría midiendo el autocorrelador (cálculo)

“Fábrica” es el ancho de la hoja del láser; “real en el cristal” es el pulso tras la dispersión acumulada;
“aparente” es el ancho que daría la traza (FWHM × 0,648); “aparente con GVM” añade el filtro del BBO de 1 mm;
“razón” es medido / aparente con GVM. Anchos en fs.

### Escenario A. Base: un paso por el cubo, espejos sin dispersión

| Nivel | Fábrica | Real en el cristal | Aparente | Aparente con GVM | Medido | Razón medido/estimado |
|---|---|---|---|---|---|---|
| 5 A | 107,0 | 120,1 | 113,5 | 119,2 | 213,1 | 1,79 |
| 6 A | 76,0 | 101,0 | 90,5 | 94,7 | 157,4 | 1,66 |
| 7 A | 54,0 | 93,9 | 81,4 | 83,3 | 151,0 | 1,81 |

### Escenario B. Un paso por el cubo, lente de 3 mm, espejos +5 y +30 fs²

| Nivel | Fábrica | Real en el cristal | Aparente | Aparente con GVM | Medido | Razón medido/estimado |
|---|---|---|---|---|---|---|
| 5 A | 107,0 | 123,7 | 115,7 | 121,2 | 213,1 | 1,76 |
| 6 A | 76,0 | 106,5 | 94,6 | 98,5 | 157,4 | 1,60 |
| 7 A | 54,0 | 101,3 | 88,0 | 89,3 | 151,0 | 1,69 |

### Escenario C. Dos pasos por el cubo (recombinación en el mismo cubo), espejos sin dispersión (descartado: la geometría real es de un paso)

| Nivel | Fábrica | Real en el cristal | Aparente | Aparente con GVM | Medido | Razón medido/estimado |
|---|---|---|---|---|---|---|
| 5 A | 107,0 | 141,5 | 126,9 | 131,6 | 213,1 | 1,62 |
| 6 A | 76,0 | 131,3 | 113,8 | 116,0 | 157,4 | 1,36 |
| 7 A | 54,0 | 134,2 | 117,6 | 115,8 | 151,0 | 1,30 |

### Escenario D. Dos pasos por el cubo, lente de 3 mm, espejos +5 y +30 fs² (descartado: la geometría real es de un paso)

| Nivel | Fábrica | Real en el cristal | Aparente | Aparente con GVM | Medido | Razón medido/estimado |
|---|---|---|---|---|---|---|
| 5 A | 107,0 | 145,4 | 129,8 | 134,3 | 213,1 | 1,59 |
| 6 A | 76,0 | 136,5 | 118,5 | 120,3 | 157,4 | 1,31 |
| 7 A | 54,0 | 141,2 | 124,7 | 122,2 | 151,0 | 1,24 |

### Escenario E. Un paso, espejos BB1-E03 con +300 fs² cada uno (borde de banda)

| Nivel | Fábrica | Real en el cristal | Aparente | Aparente con GVM | Medido | Razón medido/estimado |
|---|---|---|---|---|---|---|
| 5 A | 107,0 | 133,5 | 123,4 | 128,4 | 213,1 | 1,66 |
| 6 A | 76,0 | 120,4 | 108,0 | 110,7 | 157,4 | 1,42 |
| 7 A | 54,0 | 119,7 | 108,8 | 107,9 | 151,0 | 1,40 |

### Escenario F. Un paso, espejos BB1-E03 con −300 fs² cada uno (borde de banda)

| Nivel | Fábrica | Real en el cristal | Aparente | Aparente con GVM | Medido | Razón medido/estimado |
|---|---|---|---|---|---|---|
| 5 A | 107,0 | 113,1 | 109,0 | 115,0 | 213,1 | 1,85 |
| 6 A | 76,0 | 89,4 | 81,0 | 85,8 | 157,4 | 1,83 |
| 7 A | 54,0 | 77,8 | 65,1 | 68,1 | 151,0 | 2,22 |

Filtro de GVM sobre un pulso sin chirp (sin dispersión), anchos aparentes en fs:

| Nivel | Sin GVM | Con GVM |
|---|---|---|
| 5 A | 107,0 | 113,3 |
| 6 A | 76,0 | 81,4 |
| 7 A | 54,0 | 58,3 |

## 7. Un solo paso por el cubo: comparación sech² frente a gaussiana

Esta sección usa la geometría confirmada (cada haz atraviesa el cubo BS014 una vez) y compara dos formas de pulso.

**Método (decisión nuestra).**

- Para sech², el pulso de entrada es el de la hoja de fábrica: 107 / 76 / 54 fs a 5 / 6 / 7 A.
- Para la gaussiana se reinterpreta la misma traza de fábrica: se toma τ_fab/0,65 y se aplica el factor gaussiano
  0,7071, lo que da 116,4 / 82,7 / 58,7 fs de entrada.
- El pulso se propaga con el GDD medio de los dos brazos y el TOD del cubo.
- La traza simulada se ajusta por mínimos cuadrados con el modelo de la misma forma (como en
  `analiza_medicion.py`) y se compara con el medido del ajuste de esa misma forma: sech² 213,05 / 157,38 / 151,01 fs
  y gaussiana 237,15 / 175,69 / 169,34 fs a 5 / 6 / 7 A.

Columnas: “τ real” es el ancho del pulso en el cristal; “ensanche” es τ real menos τ de entrada; “factor” es
τ real / τ de entrada; “sin GVM” y “con GVM” son los anchos ajustados sin y con el filtro de GVM del BBO de 1 mm;
“medido − est.” es medido menos ajustado con GVM; “razón” es medido / ajustado con GVM; “% explicado” es la fracción
del ensanche medido (medido menos entrada) que explica la dispersión. Anchos en fs.

### Caso de espejos: Espejos sin dispersión (GDD de espejos = 0). Forma sech²

GDD por brazo (2 espejos / 3 espejos): 1244 / 1244 fs²; GDD usado (media): 1244 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 107,0 | 120,1 | 13,1 | 1,123 | 111,9 | 117,3 | 213,05 | 95,7 | 1,82 | 9,7 |
| 6 A | 76,0 | 101,0 | 25,0 | 1,329 | 87,5 | 91,4 | 157,38 | 66,0 | 1,72 | 18,9 |
| 7 A | 54,0 | 93,9 | 39,9 | 1,740 | 77,6 | 78,9 | 151,01 | 72,1 | 1,91 | 25,7 |

### Caso de espejos: Espejos sin dispersión (GDD de espejos = 0). Forma gaussiana

GDD por brazo (2 espejos / 3 espejos): 1244 / 1244 fs²; GDD usado (media): 1244 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 116,4 | 120,1 | 3,7 | 1,032 | 120,1 | 120,1 | 237,15 | 117,0 | 1,97 | 3,1 |
| 6 A | 82,7 | 92,6 | 9,9 | 1,120 | 92,6 | 92,6 | 175,69 | 83,1 | 1,90 | 10,7 |
| 7 A | 58,7 | 83,0 | 24,3 | 1,414 | 83,0 | 83,0 | 169,34 | 86,3 | 2,04 | 22,0 |

### Caso de espejos: BB1-E03 con +300 fs² por reflexión. Forma sech²

GDD por brazo (2 espejos / 3 espejos): 1844 / 2144 fs²; GDD usado (media): 1994 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 107,0 | 133,5 | 26,5 | 1,247 | 118,4 | 123,2 | 213,05 | 89,9 | 1,73 | 15,2 |
| 6 A | 76,0 | 120,4 | 44,4 | 1,584 | 100,5 | 102,9 | 157,38 | 54,5 | 1,53 | 33,0 |
| 7 A | 54,0 | 119,7 | 65,7 | 2,217 | 99,5 | 98,2 | 151,01 | 52,8 | 1,54 | 45,6 |

### Caso de espejos: BB1-E03 con +300 fs² por reflexión. Forma gaussiana

GDD por brazo (2 espejos / 3 espejos): 1844 / 2144 fs²; GDD usado (media): 1994 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 116,4 | 125,7 | 9,3 | 1,080 | 125,7 | 125,7 | 237,15 | 111,4 | 1,89 | 7,7 |
| 6 A | 82,7 | 106,3 | 23,7 | 1,286 | 106,3 | 106,3 | 175,69 | 69,4 | 1,65 | 25,4 |
| 7 A | 58,7 | 110,9 | 52,2 | 1,888 | 110,9 | 110,9 | 169,34 | 58,4 | 1,53 | 47,2 |

### Caso de espejos: BB1-E03 con −300 fs² por reflexión. Forma sech²

GDD por brazo (2 espejos / 3 espejos): 644 / 344 fs²; GDD usado (media): 494 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 107,0 | 109,6 | 2,6 | 1,024 | 107,8 | 113,7 | 213,05 | 99,3 | 1,87 | 6,4 |
| 6 A | 76,0 | 82,3 | 6,3 | 1,082 | 78,2 | 83,2 | 157,38 | 74,2 | 1,89 | 8,8 |
| 7 A | 54,0 | 66,8 | 12,8 | 1,238 | 59,4 | 62,9 | 151,01 | 88,1 | 2,40 | 9,2 |

### Caso de espejos: BB1-E03 con −300 fs² por reflexión. Forma gaussiana

GDD por brazo (2 espejos / 3 espejos): 644 / 344 fs²; GDD usado (media): 494 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 116,4 | 117,0 | 0,6 | 1,005 | 117,0 | 117,0 | 237,15 | 120,2 | 2,03 | 0,5 |
| 6 A | 82,7 | 84,3 | 1,6 | 1,020 | 84,3 | 84,3 | 175,69 | 91,4 | 2,08 | 1,8 |
| 7 A | 58,7 | 63,2 | 4,5 | 1,076 | 63,2 | 63,2 | 169,34 | 106,1 | 2,68 | 4,0 |

### Lectura (sin lente)

(a) Con espejos sin dispersión el GDD por brazo es 1244 fs². El pulso sech² se ensancha de verdad +13,1 / +25,0 /
+39,9 fs (factores 1,123 / 1,329 / 1,740) y el gaussiano +3,7 / +9,9 / +24,3 fs (1,032 / 1,120 / 1,414). La sech²
se ensancha más con el mismo GDD porque, para el mismo FWHM, tiene más ancho de banda.

(b) El autocorrelador reportaría 117,3 / 91,4 / 78,9 fs (sech²) o 120,1 / 92,6 / 83,0 fs (gaussiana), frente a
medidos de 213,05 / 157,38 / 151,01 fs y 237,15 / 175,69 / 169,34 fs. La dispersión explica entre el 10 % y el
26 % del ensanche medido con sech² y entre el 3 % y el 22 % con gaussiana.

(c) La conclusión no depende de la forma: la razón medido/estimado queda en 1,72–1,91 con sech² y en 1,90–2,04
con gaussiana.

(d) Aun con +300 fs² por espejo BB1-E03, la dispersión explicaría como máximo ≈ 46–47 % del ensanche a 7 A y
8–15 % a 5 A.

(e) Con la gaussiana el filtro de GVM no cambia el ancho ajustado: el espectro del segundo armónico de dos
gaussianas con el mismo chirp no depende del retardo. Con sech² el filtro lo sube unos 1–5 fs (con espejos sin
dispersión: 5,5 / 3,8 / 1,3 fs a 5 / 6 / 7 A; en el caso +300 fs² a 7 A lo baja 1,3 fs, y en el caso −300 fs² a
5 A lo sube 5,9 fs; cifras de la resta de las columnas con y sin GVM).

### Con la lente supuesta LA1131-B (caso de referencia de la nota)

Desde aquí el **caso de referencia** de la nota es un paso por el cubo, lente LA1131-B (supuesta) y espejos sin
dispersión. Los datos de la lente son de catálogo (sección 2); su GDD es cálculo (5,3 mm × 46,57 fs²/mm); los GDD de
los espejos siguen siendo supuestos. Se conservan los tres casos sin lente de arriba como comparación. Todo sale de
la clave `un_paso_sech2_vs_gauss` del JSON.

#### Presupuesto del brazo de 2 espejos

| Parte | Espejos sin dispersión (fs²) | BB1-E03 +300 fs² (fs²) | BB1-E03 −300 fs² (fs²) |
|---|---|---|---|
| 2 espejos de plata PF10-03-P01 | 0 | 0 | 0 |
| cubo BS014, 1 paso(s) de 25,4 mm de N-BK7 | 1183 | 1183 | 1183 |
| 2 espejos BB1-E03 | 0 | 600 | −600 |
| lente, 5,3 mm de N-BK7 | 247 | 247 | 247 |
| aire, 1 m | 22 | 22 | 22 |
| BBO, hasta la mitad (0,5 mm) | 39 | 39 | 39 |
| **GDD total, brazo de 2** | **1491** | **2091** | **891** |
| GDD total, brazo de 3 | 1491 | 2391 | 591 |
| GDD usado (media) | 1491 | 2241 | 741 |

La lente LA1131-B aporta 247 fs²; el total por brazo pasa de 1244 a 1491 fs² (espejos sin dispersión). El cubo
sigue siendo el 79 % del total (1182,9 / 1490,6 de las partes del JSON).

#### Comparación de las tres lentes (espejos sin dispersión)

| Lente | Referencia | Focal (mm) | Espesor central (mm) | GDD de la lente (fs²) | GDD total por brazo (fs²) |
|---|---|---|---|---|---|
| Referencia | LA1131-B | 49,8 | 5,3 | 247 | 1491 |
| Alternativa | LA1608-B | 74,8 | 4,1 | 191 | 1435 |
| Alternativa | LA1509-B | 99,7 | 3,6 | 168 | 1411 |

#### Lente LA1131-B, espejos sin dispersión (GDD de espejos = 0) — caso de referencia. Forma sech²

GDD por brazo (2 espejos / 3 espejos): 1491 / 1491 fs²; GDD usado (media): 1491 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 107,0 | 124,4 | 17,4 | 1,162 | 113,8 | 119,0 | 213,05 | 94,0 | 1,79 | 11,3 |
| 6 A | 76,0 | 107,4 | 31,4 | 1,413 | 91,5 | 94,9 | 157,38 | 62,5 | 1,66 | 23,3 |
| 7 A | 54,0 | 102,5 | 48,5 | 1,899 | 84,6 | 85,1 | 151,01 | 65,9 | 1,78 | 32,0 |

#### Lente LA1131-B, espejos sin dispersión (GDD de espejos = 0) — caso de referencia. Forma gaussiana

GDD por brazo (2 espejos / 3 espejos): 1491 / 1491 fs²; GDD usado (media): 1491 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 116,4 | 121,7 | 5,3 | 1,045 | 121,7 | 121,7 | 237,15 | 115,5 | 1,95 | 4,4 |
| 6 A | 82,7 | 96,6 | 13,9 | 1,169 | 96,6 | 96,6 | 175,69 | 79,1 | 1,82 | 15,0 |
| 7 A | 58,7 | 91,6 | 32,9 | 1,560 | 91,7 | 91,7 | 169,34 | 77,7 | 1,85 | 29,8 |

#### Lente LA1131-B, BB1-E03 con +300 fs² por reflexión. Forma sech²

GDD por brazo (2 espejos / 3 espejos): 2091 / 2391 fs²; GDD usado (media): 2241 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 107,0 | 138,0 | 31,0 | 1,290 | 120,9 | 125,4 | 213,05 | 87,6 | 1,70 | 17,4 |
| 6 A | 76,0 | 126,6 | 50,6 | 1,666 | 105,1 | 107,0 | 157,38 | 50,3 | 1,47 | 38,1 |
| 7 A | 54,0 | 128,0 | 74,0 | 2,370 | 107,1 | 104,9 | 151,01 | 46,1 | 1,44 | 52,5 |

#### Lente LA1131-B, BB1-E03 con +300 fs² por reflexión. Forma gaussiana

GDD por brazo (2 espejos / 3 espejos): 2091 / 2391 fs²; GDD usado (media): 2241 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 116,4 | 128,1 | 11,7 | 1,100 | 128,1 | 128,1 | 237,15 | 109,1 | 1,85 | 9,6 |
| 6 A | 82,7 | 111,7 | 29,0 | 1,351 | 111,7 | 111,7 | 175,69 | 64,0 | 1,57 | 31,2 |
| 7 A | 58,7 | 121,0 | 62,2 | 2,059 | 121,0 | 121,0 | 169,34 | 48,4 | 1,40 | 56,3 |

#### Lente LA1131-B, BB1-E03 con −300 fs² por reflexión. Forma sech²

GDD por brazo (2 espejos / 3 espejos): 891 / 591 fs²; GDD usado (media): 741 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 107,0 | 112,4 | 5,4 | 1,051 | 108,8 | 114,6 | 213,05 | 98,4 | 1,86 | 7,2 |
| 6 A | 76,0 | 88,1 | 12,1 | 1,159 | 80,6 | 85,3 | 157,38 | 72,1 | 1,84 | 11,5 |
| 7 A | 54,0 | 75,9 | 21,9 | 1,405 | 64,7 | 67,5 | 151,01 | 83,5 | 2,24 | 13,9 |

#### Lente LA1131-B, BB1-E03 con −300 fs² por reflexión. Forma gaussiana

GDD por brazo (2 espejos / 3 espejos): 891 / 591 fs²; GDD usado (media): 741 fs².

| Nivel | τ entrada | τ real en el cristal | Ensanche real | Factor real | τ ajustado sin GVM | τ ajustado con GVM | τ medido | Medido − est. | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|---|---|---|---|---|
| 5 A | 116,4 | 117,7 | 1,3 | 1,011 | 117,7 | 117,7 | 237,15 | 119,4 | 2,01 | 1,1 |
| 6 A | 82,7 | 86,3 | 3,7 | 1,044 | 86,3 | 86,3 | 175,69 | 89,4 | 2,04 | 3,9 |
| 7 A | 58,7 | 68,4 | 9,6 | 1,164 | 68,4 | 68,4 | 169,34 | 101,0 | 2,48 | 8,7 |

#### Otras dos lentes de la serie (espejos sin dispersión)

LA1509-B (f = 100 mm): GDD de la lente 168 fs²; GDD por brazo 1411 fs².

| Nivel | Forma | τ real en el cristal | τ ajustado con GVM | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|
| 5 A | sech² | 123,0 | 118,5 | 1,80 | 10,8 |
| 6 A | sech² | 105,4 | 93,8 | 1,68 | 21,8 |
| 7 A | sech² | 99,8 | 83,1 | 1,82 | 30,0 |
| 5 A | gaussiana | 121,2 | 121,2 | 1,96 | 3,9 |
| 6 A | gaussiana | 95,3 | 95,3 | 1,84 | 13,5 |
| 7 A | gaussiana | 88,8 | 88,8 | 1,91 | 27,2 |

LA1608-B (f = 75 mm): GDD de la lente 191 fs²; GDD por brazo 1435 fs².

| Nivel | Forma | τ real en el cristal | τ ajustado con GVM | Razón medido/estimado | % del ensanche explicado |
|---|---|---|---|---|---|
| 5 A | sech² | 123,4 | 118,6 | 1,80 | 11,0 |
| 6 A | sech² | 106,0 | 94,1 | 1,67 | 22,2 |
| 7 A | sech² | 100,6 | 83,7 | 1,81 | 30,6 |
| 5 A | gaussiana | 121,3 | 121,3 | 1,95 | 4,1 |
| 6 A | gaussiana | 95,7 | 95,7 | 1,84 | 14,0 |
| 7 A | gaussiana | 89,6 | 89,6 | 1,89 | 27,9 |
### Lectura con la lente supuesta LA1131-B

(a) Con ese total de 1491 fs² por brazo, el pulso sech² llega al cristal con 124,4 / 107,4 / 102,5 fs (entra con
107 / 76 / 54 fs), es decir, +17,4 / +31,4 / +48,5 fs. El gaussiano llega con 121,7 / 96,6 / 91,6 fs (entra con
116,4 / 82,7 / 58,7 fs), +5,3 / +13,9 / +32,9 fs.

(b) El autocorrelador reportaría 119,0 / 94,9 / 85,1 fs (sech²) o 121,7 / 96,6 / 91,7 fs (gaussiana), frente a
213,05 / 157,38 / 151,01 fs y 237,15 / 175,69 / 169,34 fs medidos. La dispersión explica el 11 / 23 / 32 % del
ensanche medido con sech² y el 4 / 15 / 30 % con gaussiana; la razón medido/estimado queda en 1,66–1,79 (sech²) y
1,82–1,95 (gaussiana).

(c) Cambiar la lente por la de 75 o 100 mm mueve poco el resultado: con sech² el ancho ajustado con GVM cambia
menos de 2 fs (119,0 / 94,9 / 85,1 fs con la LA1131-B frente a 118,5 / 93,8 / 83,1 fs con la LA1509-B); con
gaussiana el cambio llega a 2,8 fs a 7 A (91,7 frente a 88,8 fs). La elección de la lente no es crítica.

(d) Aun sumando +300 fs² por espejo BB1-E03 (GDD usado ≈ 2241 fs²), la dispersión explicaría como máximo el 53 %
(sech²) y el 56 % (gaussiana) del ensanche a 7 A, y el 17 % y 10 % a 5 A.

(e) Para explicar todo lo medido harían falta 8270 / 4445 / 3464 fs² (problema inverso, sección 8), entre 2,3 y 5,5
veces el total estimado de 1491 fs².

## 8. Problema inverso y curva ancho aparente frente a GDD

Problema inverso (cálculo): GDD que haría falta para que el ancho aparente coincida con el medido.

| Nivel | GDD necesario (fs²) | Equivale a (mm de N-BK7) |
|---|---|---|
| 5 A | 8270 | 178 |
| 6 A | 4445 | 95 |
| 7 A | 3464 | 74 |

Curva del ancho aparente (fs) frente al GDD total (fs²), pulso sech² limitado por transformada (cálculo; se
muestra cada 1000 fs²; el JSON la trae cada 500 fs²):

| GDD (fs²) | 5 A | 6 A | 7 A |
|---|---|---|---|
| 0 | 107,0 | 76,0 | 54,0 |
| 1000 | 111,3 | 86,2 | 74,4 |
| 2000 | 121,6 | 105,0 | 104,2 |
| 3000 | 134,4 | 125,8 | 135,9 |
| 4000 | 148,4 | 147,5 | 168,7 |
| 5000 | 163,0 | 169,8 | 202,4 |
| 6000 | 178,0 | 192,6 | 236,6 |
| 7000 | 193,3 | 215,8 | 271,3 |
| 8000 | 208,8 | 239,3 | 306,2 |
| 9000 | 224,6 | 263,0 | 341,0 |
| 10000 | 240,5 | 287,0 | 375,3 |
| 11000 | 256,6 | 311,2 | 408,8 |
| 12000 | 272,9 | 335,3 | 440,9 |

## 9. Interpretación

1. El elemento dominante es el vidrio del cubo: ≈ 1183 fs² por paso (79 % del total de 1491 fs² del caso de
   referencia con la lente supuesta LA1131-B, que aporta 247 fs²). Los espejos, el aire y el cristal suman del orden
   de decenas de fs² si los espejos se portan bien.
2. Los dos brazos acumulan prácticamente lo mismo; la única diferencia es un espejo BB1-E03 (2 frente a 3), es
   decir, un GDD de un espejo, desconocido. Si fuera grande (±300 fs²), la traza sería una correlación cruzada
   de dos pulsos algo distintos, pero el efecto sobre el ancho es pequeño (comparar los escenarios E y F con B).
3. La dispersión estimada **sí ensancha de forma apreciable** los pulsos cortos: en el escenario base A un pulso
   de 54 fs llega al cristal con ≈ 94 fs reales (93,9 fs en la tabla), y con dos pasos por el cubo (C) con
   ≈ 134 fs (134,2 fs; escenario C, descartado por la geometría de un paso). El autocorrelador mide el pulso en el
   cristal, no el que sale del láser.
4. En el caso de referencia (LA1131-B supuesta, sección 7) la dispersión explica el 11 / 23 / 32 % del ensanche medido
   con sech² y el 4 / 15 / 30 % con gaussiana (razón 1,66–1,79 y 1,82–1,95); con +300 fs² por espejo, como máximo el
   53 % y el 56 % a 7 A. Pero **no alcanza para explicar lo medido**: en los seis escenarios la razón medido/estimado queda entre 1,24
   y 2,22 (los valores por escenario y nivel están en la sección 6); en los cuatro escenarios de un paso (A, B, E
   y F) queda entre 1,40 y 2,22. El problema inverso da que harían falta ≈ 8270, 4445 y 3464 fs² (5, 6 y 7 A),
   equivalentes a 178, 95 y 74 mm de N-BK7; ningún GDD único explica los tres niveles, y el de 5 A es el más
   lejano. La sección 7 muestra que esto no depende de la forma del pulso (sech² o gaussiana).
5. Esa convergencia de los anchos de 6 A y 7 A solo aparecía con dos pasos por el cubo (escenarios C y D), que no
   es nuestra geometría.
6. El cristal de 1 mm: GVM ≈ 207 fs/mm entre 780 nm (o) y 390 nm (e), comparable a la duración de los pulsos; en
   un pulso sin chirp ensancha la traza aparente unos 4–6 fs (sección 6, filtro de GVM sin chirp). El ángulo de
   ajuste de fase a 780 nm es 29,94° frente al corte de 29°: basta inclinar el cristal ≈ 1,6° (externo).
7. Limitaciones: supone que el pulso sale del láser limitado por transformada y con el ancho de fábrica (si sale
   con chirp, el vidrio puede ensancharlo más o comprimirlo; la hoja del Carmel X-780 ofrece pre-chirp opcional de
   hasta −62 000 fs²); el GDD de los espejos es desconocido; la lente es un supuesto (LA1131-B, referencia
   real por confirmar) y las distancias en aire no están confirmadas (la geometría de un paso por el cubo sí); la forma sech² es un supuesto. Siguen abiertas las otras explicaciones que ya declara el
   informe (el factor 2 de τ = 2Δx/c nunca se verificó; estado del láser).

## 10. Datos que faltan para cerrar la estimación (para Juan Esteban)

- Confirmar qué referencia es cada espejo (grabado en el borde o el reverso).
- Ángulo de incidencia y polarización en los espejos.
- Confirmar la referencia real de la lente (hoy supuesta LA1131-B, 5,3 mm de N-BK7); material y espesor de
  cualquier otro vidrio en el camino (filtros, ventanas).
- Distancias en aire de cada brazo.
- Si el láser tiene pre-chirp.

## 11. Fuentes

- Thorlabs, BB1-E03 (consultado el 9 dic 2026): https://www.thorlabs.com/fused-silica-broadband-dielectric-mirrors?pn=BB1-E03
- Thorlabs, PF10-03-P01 (consultado el 9 dic 2026): https://www.thorlabs.com/protected-silver-mirrors?pn=PF10-03-P01
- Thorlabs, BS014 (consultado el 9 dic 2026): https://www.thorlabs.com/item/BS014
- EKSMA Optics, nota técnica de cristales ultradelgados (dato tomado de un resultado de búsqueda, no verificado en
  el PDF): https://eksmaoptics.com/out/media/EKSMA_Optics_Ultrathin_Nonlinear_Crystals.pdf
- Thorlabs, lente supuesta LA1131-B y familia LA1608-B, LA1509-B (consultado el 9 dic 2026): https://www.thorlabs.com/n-bk7-plano-convex-lenses-ar-coating-650---1050-nm?pn=LA1131-B
- N-BK7: ecuación de Sellmeier del fabricante (SCHOTT AG, hoja de datos N-BK7 517642.251).
- Sílice fundida: I. H. Malitson, 1965 (ecuación de Sellmeier).
- BBO: D. Eimerl et al., 1987 (ecuaciones de Sellmeier).
- Aire: ecuación de Edlén actualizada por Birch y Downs (Metrologia 30, 1993, p. 155-162), aire seco estándar (15 °C, 101 325 Pa).
- Script y datos: `scripts/trabajo-practico/estima_dispersion.py`, `trabajo-practico/dispersion/estimacion_dispersion.json`.
