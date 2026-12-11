# Plan experimental — Taller «Fábrica de Concentrado para Animales»

> **Borrador para aprobación del equipo — 25 nov 2026. No se ha corrido ninguna corrida del diseño.** Actualizado el 26 nov 2026.

Fuentes: resumen del caso (`resumen-caso.md`, que remite al PDF del caso); teoría en
`notas/diseno-robusto/Teoria_Disenos_Robustos.pdf` («guía §…»); Montgomery, fichas `notas/montgomery/cap-08-factoriales-fraccionados-2k-p.md`
(tabla XII(g)) y `cap-11b-mezclas-evop-diseno-robusto.md` (§11-7). La hoja de captura es `hoja-captura-corridas.xlsx`
y la matriz se genera con `codigo/matriz_diseno.py`.

## 1. ¿Cuál es el problema?

- Respuesta **Y = densidad del concentrado (g/dm³)**. Objetivo: **460 ± 20** (de 440 a 480).
- Situación actual (caso, pág. 10): media **470,13** y desviación estándar **68,82**.
- Meta: **minimizar la variabilidad de la densidad transmitida por el % de almidón (T)**, que es ruido, manteniendo la media en 460.
  Es un problema de diseño robusto (parámetro).

## 2. ¿Qué factores y niveles?

| Factor | Tipo | Rango del caso | Dif. mín. / máx. | Nivel −1 | Nivel +1 | Separación | Máx. permitido |
|---|---|---|---|---|---|---|---|
| A — % de grasa añadida | Controlable | 0 % a 5 % (continuo) | 0,2 / 2 | 1,0 | 3,0 | 2 | 2 |
| B — Caudal de alimentación (rpm) | Controlable | solo 40 o 60 rpm | — | 40 | 60 | 20 | únicos posibles |
| C — Apertura del plato de restricción (%) | Controlable | 50 % a 100 % (continuo) | 5 / 20 | 70 | 90 | 20 | 20 |
| D — Temperatura de entrada al extruder (°C) | Controlable | 70 °C a 90 °C (continuo) | 5 / 10 | 80 | 90 | 10 | 10 |
| E — Caudal de agua (l/min) | Controlable | 200 a 400 l/min (continuo) | 20 / 100 | 200 | 300 | 100 | 100 |
| T — % de almidón en las harinas | RUIDO | bajo (55–65 %) o alto (65–75 %) | — | Bajo (55–65 %) | Alto (65–75 %) | — | — |

Justificación de los niveles:

- (a) Están **centrados en las condiciones actuales** A = 2, C = 80, D = 85, E = 250 (caso, pág. 10), la región de operación conocida.
- (b) La **separación es igual a la diferencia máxima permitida**: la mayor señal posible sin salir de la zona donde el caso admite linealidad.
- (c) Todos los niveles están **dentro del rango** del caso (E = 200 es el límite inferior).
- (d) **Alcanzables en el simulador** (verificado por el equipo el 26 nov 2026): paso de las barras A = 0,1, C = 1, D = 1 y E = 2; B y T son selecciones discretas. Todos los niveles del diseño (A 1,0/3,0; C 70/90; D 80/90; E 200/300) y los de la prueba previa (A 2,0; C 80; D 85; E 250) se pueden fijar exactamente.

## 3. ¿Qué diseño y por qué?

**Arreglo combinado 2^(6−1) de resolución VI**, generador **T = ABCDE**, relación de definición **I = ABCDET**
(Montgomery, tabla XII(g), con T en el lugar de la sexta letra), **32 corridas**.

Propiedades verificadas (salida de `matriz_diseno.py`):

- **22 parámetros** (media, 6 principales y 15 interacciones dobles), **ortogonales y estimables**.
- Los efectos principales quedan aliados con interacciones de 5 factores y las interacciones dobles con interacciones de 4.
- Los cinco controles forman un **2^5 completo**; T queda **16 veces en cada nivel**.
- Quedan **10 gl para el error** usando las interacciones triples (supuestas despreciables).

Por qué no otras opciones:

- **No 16 corridas:** ninguna fracción regular 2^(6−2) deja libres de interacciones dobles los principales y las 5 interacciones con T (con la estándar, AT = DE, BT = CD…).
- **No el cruzado 2^(5−1) × T (también 32):** en el combinado las interacciones control×control quedan aliadas con interacciones de 4 factores en vez de 3, y los controles forman un 2^5 completo (guía §8.5).
- **No 64 corridas:** excede el límite de 40.

## 4. ¿Qué modelo y qué hipótesis?

y = β0 + Σ βᵢ xᵢ + Σ βᵢⱼ xᵢ xⱼ + γ z + Σ δᵢ xᵢ z + ε

- Media: E_z(y) = parte del modelo sin z.
- Varianza: V_z(y) = σ_z² (γ + Σ δᵢ xᵢ)² + σ² (Montgomery §11-7.2).
- Hipótesis para cada término: **H0: efecto = 0** frente a **HA: efecto ≠ 0**. Las hipótesis clave son las de **δ_A … δ_E** (interacciones AT, BT, CT, DT, ET).
- **Supuesto declarado:** σ_z² = 1 si los lotes de almidón bajo y alto son igual de frecuentes (el caso no lo dice) (guía §8.3).

## 5. ¿Cómo se correrá?

Orden aleatorio **fijo**, semilla **20261125**. Tabla completa de las 32 corridas (tal como está en `codigo/matriz_aleatorizada.csv`):

| Orden de corrida | Orden estándar | A | B | C | D | E | T | A (% grasa) | B (rpm) | C (%) | D (°C) | E (l/min) | T (almidón) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 29 | -1 | -1 | 1 | 1 | 1 | 1 | 1.0 | 40 | 90 | 90 | 300 | Alto (65-75)% |
| 2 | 17 | -1 | -1 | -1 | -1 | 1 | 1 | 1.0 | 40 | 70 | 80 | 300 | Alto (65-75)% |
| 3 | 20 | 1 | 1 | -1 | -1 | 1 | 1 | 3.0 | 60 | 70 | 80 | 300 | Alto (65-75)% |
| 4 | 24 | 1 | 1 | 1 | -1 | 1 | -1 | 3.0 | 60 | 90 | 80 | 300 | Bajo (55-65)% |
| 5 | 14 | 1 | -1 | 1 | 1 | -1 | 1 | 3.0 | 40 | 90 | 90 | 200 | Alto (65-75)% |
| 6 | 7 | -1 | 1 | 1 | -1 | -1 | -1 | 1.0 | 60 | 90 | 80 | 200 | Bajo (55-65)% |
| 7 | 6 | 1 | -1 | 1 | -1 | -1 | -1 | 3.0 | 40 | 90 | 80 | 200 | Bajo (55-65)% |
| 8 | 32 | 1 | 1 | 1 | 1 | 1 | 1 | 3.0 | 60 | 90 | 90 | 300 | Alto (65-75)% |
| 9 | 22 | 1 | -1 | 1 | -1 | 1 | 1 | 3.0 | 40 | 90 | 80 | 300 | Alto (65-75)% |
| 10 | 28 | 1 | 1 | -1 | 1 | 1 | -1 | 3.0 | 60 | 70 | 90 | 300 | Bajo (55-65)% |
| 11 | 13 | -1 | -1 | 1 | 1 | -1 | -1 | 1.0 | 40 | 90 | 90 | 200 | Bajo (55-65)% |
| 12 | 31 | -1 | 1 | 1 | 1 | 1 | -1 | 1.0 | 60 | 90 | 90 | 300 | Bajo (55-65)% |
| 13 | 18 | 1 | -1 | -1 | -1 | 1 | -1 | 3.0 | 40 | 70 | 80 | 300 | Bajo (55-65)% |
| 14 | 5 | -1 | -1 | 1 | -1 | -1 | 1 | 1.0 | 40 | 90 | 80 | 200 | Alto (65-75)% |
| 15 | 15 | -1 | 1 | 1 | 1 | -1 | 1 | 1.0 | 60 | 90 | 90 | 200 | Alto (65-75)% |
| 16 | 1 | -1 | -1 | -1 | -1 | -1 | -1 | 1.0 | 40 | 70 | 80 | 200 | Bajo (55-65)% |
| 17 | 30 | 1 | -1 | 1 | 1 | 1 | -1 | 3.0 | 40 | 90 | 90 | 300 | Bajo (55-65)% |
| 18 | 27 | -1 | 1 | -1 | 1 | 1 | 1 | 1.0 | 60 | 70 | 90 | 300 | Alto (65-75)% |
| 19 | 26 | 1 | -1 | -1 | 1 | 1 | 1 | 3.0 | 40 | 70 | 90 | 300 | Alto (65-75)% |
| 20 | 12 | 1 | 1 | -1 | 1 | -1 | 1 | 3.0 | 60 | 70 | 90 | 200 | Alto (65-75)% |
| 21 | 2 | 1 | -1 | -1 | -1 | -1 | 1 | 3.0 | 40 | 70 | 80 | 200 | Alto (65-75)% |
| 22 | 16 | 1 | 1 | 1 | 1 | -1 | -1 | 3.0 | 60 | 90 | 90 | 200 | Bajo (55-65)% |
| 23 | 10 | 1 | -1 | -1 | 1 | -1 | -1 | 3.0 | 40 | 70 | 90 | 200 | Bajo (55-65)% |
| 24 | 9 | -1 | -1 | -1 | 1 | -1 | 1 | 1.0 | 40 | 70 | 90 | 200 | Alto (65-75)% |
| 25 | 11 | -1 | 1 | -1 | 1 | -1 | -1 | 1.0 | 60 | 70 | 90 | 200 | Bajo (55-65)% |
| 26 | 3 | -1 | 1 | -1 | -1 | -1 | 1 | 1.0 | 60 | 70 | 80 | 200 | Alto (65-75)% |
| 27 | 8 | 1 | 1 | 1 | -1 | -1 | 1 | 3.0 | 60 | 90 | 80 | 200 | Alto (65-75)% |
| 28 | 4 | 1 | 1 | -1 | -1 | -1 | -1 | 3.0 | 60 | 70 | 80 | 200 | Bajo (55-65)% |
| 29 | 19 | -1 | 1 | -1 | -1 | 1 | -1 | 1.0 | 60 | 70 | 80 | 300 | Bajo (55-65)% |
| 30 | 21 | -1 | -1 | 1 | -1 | 1 | -1 | 1.0 | 40 | 90 | 80 | 300 | Bajo (55-65)% |
| 31 | 23 | -1 | 1 | 1 | -1 | 1 | 1 | 1.0 | 60 | 90 | 80 | 300 | Alto (65-75)% |
| 32 | 25 | -1 | -1 | -1 | 1 | 1 | -1 | 1.0 | 40 | 70 | 90 | 300 | Bajo (55-65)% |

Protocolo:

1. Correr las 32 en **una sola sesión y en ese orden**.
2. Antes de «Almacenar», **verificar que la fila mostrada por el simulador coincide con la planeada**.
3. Anotar Y en la hoja de captura y después pulsar «Nuevo».
4. Si se almacena una corrida con un valor equivocado, **no se oculta ni se repite a escondidas**: se anota tal cual y se documenta la desviación.
5. Fuera de la prueba previa (sección 9) **no se usa «Experimentar» para tantear combinaciones**.

## 6. ¿Cómo se analizará?

- **ANOVA** con columnas SV, SS, DF, MS, F0, P-Value; gráfica normal/seminormal de efectos; reducción jerárquica del modelo.
- **Supuestos**, con prueba gráfica y analítica: normalidad de residuos; varianza constante contra ajustados y contra cada factor; independencia contra el orden de corrida.
- Gráficas de interacción control×T; modelos de media y de varianza.
- **Optimización:** minimizar la desviación transmitida sujeto a E_z(y) = 460 dentro de la región ensayada [−1, 1] (sin extrapolar). Reportar la pérdida esperada y la fracción estimada dentro de 440–480.
- Software: **Minitab**.

## 7. ¿Qué pasa según el resultado?

- **(a) Si alguna δ es significativa:** elegir controles que reduzcan la pendiente de T y ajustar la media con un factor que no afecte la varianza, si existe.
- **(b) Si ninguna δ es significativa:** no hay problema de diseño robusto con estos factores; se reporta así. El diseño sigue sirviendo como factorial (efectos sobre la media y efectos de dispersión en residuos) y se recomienda actuar sobre la fuente (control del almidón con proveedores) u otras causas.
- No se anticipa cuál ocurrirá.

## 8. ¿Qué se hace con las 8 corridas restantes?

Se decide **tras analizar las 32**. Uso previsto:

- **4 corridas de confirmación** en las condiciones recomendadas (2 con T bajo y 2 con T alto).
- **4 de contingencia**, p. ej. puntos centrales A = 2,0, C = 80, D = 85, E = 250 en cada combinación de B y T para revisar curvatura, o aumentar el diseño si hay alias que resolver.

Usar 32 de 40 en la primera tanda supera la regla del 25 % de Montgomery (cap. 1); se justifica porque con 16 no se separan los efectos esenciales.

## 9. Prueba previa del simulador (no forma parte del diseño)

Correr **dos veces la misma combinación**, en las condiciones actuales **A = 2,0, B = 60, C = 80, D = 85, E = 250, T = Bajo**, **sin almacenar**, y anotar ambas Y.

- Si difieren, el error aleatorio funciona.
- Si son idénticas, **detenerse**.

Se reporta en el informe como verificación. Hoja «Prueba previa» de la hoja de captura.

## 10. Anexo: activación de complementos de Excel

1. Archivo > Opciones > Complementos > Administrar: **Complementos de Excel** > Ir.
2. Marcar **«Herramientas para análisis»** y **«Herramientas para análisis – VBA»** > Aceptar.
3. Cerrar y reabrir Excel.
4. Abrir la **COPIA** `.xls`; pulsar «Habilitar contenido» si aparece la barra.
5. En *Bienvenido!* elegir **«Microsoft Excel 2010®»** (equipo con Office 2021; las opciones 2007 y 2010 usan el mismo complemento `ATPVBAEN.XLAM`).
6. Pulsar «Comenzar».

## Pendientes antes de correr

- [ ] Aprobación del equipo.
- [ ] Prueba previa (sección 9).
- [x] Verificar el paso de las barras C, D y E del simulador (26 nov 2026: A 0,1; C 1; D 1; E 2).
