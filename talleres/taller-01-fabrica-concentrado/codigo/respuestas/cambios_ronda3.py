"""Textos de los cambios que la ronda 3 aplica al Word; los usan el PDF de respuestas y el parche del documento."""

# Comentario 4: frase nueva al inicio del párrafo «Con p = 0,5 se tiene…» (justo después de las ecuaciones de E(T) y V(T))
C4_INICIO_PARRAFO = "Con p = 0,5 se tiene"
C4_NUEVA = ("Estas dos expresiones salen de las definiciones de valor esperado y varianza para una variable que toma dos valores "
            "(Montgomery, 2004, §2-2); la media y la desviación de la densidad se obtienen al llevarlas al modelo de respuesta con ruido aleatorio "
            "(Montgomery, 2004, §11-7.2). La derivación es del equipo. ")

# Comentario 5: al final del párrafo «La desviación máxima que M1 permite…»
C5_FINAL_ANTERIOR = "Se declara como limitación del análisis."
C5_NUEVA = (" Esto es distinto del objetivo: con p = 0 (solo lotes de almidón bajo) la media predicha, 462,57, queda cerca de 460 y la desviación baja a 9,06 g/dm³, "
            "que es lo que sustenta la recomendación de la sección 7.1.")

# Comentario 9
C9_PARRAFO_SUELTO = "Tampoco se detectaron efectos de dispersión."
C9_FINAL_ANTERIOR = "no hay problema de diseño robusto con estos factores."
C9_NUEVA = " Tampoco se detectaron efectos de dispersión (sección 5.5): ningún factor cambia la variabilidad que queda después de descontar el almidón."

# Comentario 10
C10_ANTES = "ni en el centro (no hay indicio de curvatura) ni fuera de la región"
C10_DESPUES = "ni en el centro (con lo que entregan las corridas de confirmación no hay indicio de curvatura) ni fuera de la región"

# Comentario 11 (tres sitios)
C11A_ANTES = ", y la única vía es controlar el almidón de la harina."
C11A_DESPUES = (". Con los factores estudiados el problema no tiene solución dentro del proceso: como el caso trata el almidón como un factor que no se controla en producción, "
                "la mejora tendría que venir de la compra y recepción de la harina, lo que queda como recomendación (sección 7.1) y no como resultado del experimento.")
C11B_ANTES = "; la única vía es controlar el almidón de la harina (comprar o especificar harina de almidón bajo, 55–65 %)."
C11B_DESPUES = ". Con los factores estudiados no queda margen dentro del proceso; la mejora tendría que venir de la harina que se compra (sección 7.1)."
C11C1_ANTES = "Actuar sobre la harina:"
C11C1_DESPUES = ("El caso trata el almidón como un factor que no se controla en producción, de modo que esta recomendación es de gestión de compras y está fuera de lo que el experimento ensayó. "
                 "Actuar sobre la harina:")
C11C2_ANTES = "de modo que controlar el almidón es la vía que sí reduce la variabilidad."
C11C2_DESPUES = "de modo que reducir la variación del almidón que llega a la planta es la vía que estos datos señalan para reducir la variabilidad."
