"""
Textos y fórmulas de las fichas educativas de procesamiento.

Este módulo solo contiene datos (sin componentes de Dash).
Los textos se muestran en el botón de información «?» de la tarjeta
«Controles de procesamiento» (ver modulos/procesamiento.py).

Cada ficha tiene:
    titulo      : nombre del método
    que_hace    : qué hace y para qué sirve
    formula     : lista de líneas (fórmula o regla)
    variables   : lista de (símbolo, significado)
    pasos       : pasos de aplicación
    parametros  : lista de textos (parámetros y qué ocurre al cambiarlos)
    ejemplo     : lista de líneas con un ejemplo numérico
    mascara     : (solo filtros, opcional) líneas de la máscara de ejemplo
    mascara_nota: (solo filtros, opcional) aclaración sobre la máscara
    titulo_pasos / titulo_parametros : (opcional) cambian el nombre de
                  esas secciones
    extra       : (opcional) lista de (etiqueta, texto) con secciones
                  adicionales
    ventaja     : ventaja principal
    limitacion  : limitación principal
"""

NOTA_CADENA = (
    "Si además eliges un filtro en «Filtro de imagen», el programa "
    "lo aplica después de este método (método → filtro)."
)


FICHAS_METODO = {

    # --------------------------------------------------------
    "brillo": {
        "titulo": "Brillo",
        "que_hace": (
            "Desplaza todos los niveles de gris en la misma cantidad. "
            "Sirve para aclarar u oscurecer una radiografía completa "
            "sin cambiar la diferencia entre un píxel y otro."
        ),
        "formula": [
            "g = clip(f + b, 0, 255)",
        ],
        "variables": [
            ("f", "nivel de gris original del píxel (0–255)"),
            ("b", "valor de brillo del slider (−255 a 255)"),
            ("g", "nivel de gris resultante"),
            ("clip", "recorta el resultado al rango 0–255"),
        ],
        "pasos": [
            "Se toma cada píxel de la imagen.",
            "Se le suma b (si b es negativo, se resta).",
            "Si el resultado queda por debajo de 0 pasa a 0; "
            "si supera 255 pasa a 255 (saturación).",
        ],
        "parametros": [
            "Brillo > 0: la imagen se aclara.",
            "Brillo < 0: la imagen se oscurece.",
            "Brillo = 0: no hay cambio.",
        ],
        "ejemplo": [
            "f = 200, b = +80  →  280  →  g = 255 (saturado)",
            "f = 40,  b = −60  →  −20  →  g = 0 (saturado)",
        ],
        "ventaja": "Muy simple y rápido; no altera la forma del histograma, "
                   "solo lo desplaza.",
        "limitacion": "Los píxeles que saturan en 0 o 255 pierden su "
                      "información y no se recuperan al volver a ajustar.",
    },

    # --------------------------------------------------------
    "contraste": {
        "titulo": "Contraste",
        "que_hace": (
            "Multiplica los niveles de gris por una ganancia. Sirve para "
            "aumentar o reducir la diferencia entre zonas claras y oscuras."
        ),
        "formula": [
            "g = clip(c · f, 0, 255)",
        ],
        "variables": [
            ("f", "nivel de gris original del píxel (0–255)"),
            ("c", "ganancia del slider de contraste (0.1 a 3.0)"),
            ("g", "nivel de gris resultante"),
            ("clip", "recorta el resultado al rango 0–255"),
        ],
        "pasos": [
            "Se toma cada píxel de la imagen.",
            "Se multiplica su nivel de gris por c.",
            "Se recorta el resultado a 0–255.",
        ],
        "parametros": [
            "c > 1: aumenta las diferencias, pero la imagen se aclara y "
            "los tonos altos pueden saturar en 255.",
            "c < 1: reduce las diferencias y oscurece la imagen.",
            "c = 1: no hay cambio.",
        ],
        "ejemplo": [
            "c = 2:  f = 60 → g = 120   |   f = 200 → 400 → g = 255",
        ],
        "ventaja": "Separa mejor los tonos cuando la imagen se ve "
                   "«plana» o apagada.",
        "limitacion": "Multiplica respecto del 0, no respecto de la "
                      "media: no es un contraste centrado en el gris medio, "
                      "por lo que además de contrastar aclara u oscurece "
                      "y puede saturar.",
    },

    # --------------------------------------------------------
    "brillo_contraste": {
        "titulo": "Brillo + Contraste",
        "que_hace": (
            "Combina los dos ajustes anteriores: primero se modifica el "
            "brillo y después el contraste. El orden importa."
        ),
        "formula": [
            "g1 = clip(f + b, 0, 255)",
            "g  = clip(c · g1, 0, 255)",
        ],
        "variables": [
            ("f", "nivel de gris original (0–255)"),
            ("b", "brillo (−255 a 255)"),
            ("c", "ganancia de contraste (0.1 a 3.0)"),
            ("g1", "resultado intermedio, ya recortado"),
            ("g", "nivel de gris final"),
        ],
        "pasos": [
            "Se aplica el brillo y se recorta a 0–255.",
            "Sobre ese resultado se aplica el contraste.",
            "Se vuelve a recortar a 0–255.",
        ],
        "parametros": [
            "Brillo y contraste se comportan como en sus fichas "
            "individuales.",
            "Como hay recorte en cada etapa, un píxel saturado por el "
            "brillo ya no recupera su valor al aplicar el contraste.",
        ],
        "ejemplo": [
            "f = 200, b = +80, c = 0.5",
            "Paso 1: 280 → g1 = 255   |   Paso 2: 0.5 · 255 → g ≈ 127",
            "(sin el recorte intermedio habría dado 140)",
        ],
        "ventaja": "Permite ajustar luminosidad y separación de tonos "
                   "en una sola operación.",
        "limitacion": "El resultado depende del orden y del recorte "
                      "intermedio; invertir el orden daría otra imagen.",
    },

    # --------------------------------------------------------
    "gamma": {
        "titulo": "Corrección Gamma",
        "que_hace": (
            "Modifica los tonos de forma no lineal: cambia sobre todo los "
            "grises intermedios y deja casi fijos el negro y el blanco."
        ),
        "formula": [
            "g = 255 · (f / 255)^γ",
        ],
        "variables": [
            ("f", "nivel de gris original (0–255)"),
            ("f / 255", "nivel normalizado entre 0 y 1"),
            ("γ", "valor gamma del slider (0.1 a 5.0)"),
            ("g", "nivel de gris resultante"),
        ],
        "pasos": [
            "Se normaliza cada píxel dividiéndolo entre 255.",
            "Se eleva el valor normalizado a la potencia γ.",
            "Se multiplica por 255 para volver a la escala 0–255.",
        ],
        "parametros": [
            "γ < 1: en esta implementación suele aclarar los tonos "
            "intermedios.",
            "γ > 1: suele oscurecerlos.",
            "γ = 1: no hay cambio.",
        ],
        "ejemplo": [
            "f = 128 (≈ 0.5 normalizado)",
            "γ = 0.5  →  g ≈ 180 (más claro)",
            "γ = 2.0  →  g ≈ 64 (más oscuro)",
        ],
        "ventaja": "Realza detalles en zonas claras u oscuras sin "
                   "saturar tan rápido como el brillo.",
        "limitacion": "Con valores extremos de γ se comprimen muchos "
                      "tonos en pocos niveles y se pierde detalle.",
    },

    # --------------------------------------------------------
    "ghe": {
        "titulo": "Ecualización global (GHE)",
        "que_hace": (
            "Redistribuye los niveles de gris para que usen todo el rango "
            "disponible. Sirve para mejorar el contraste cuando la imagen "
            "ocupa solo una parte del histograma."
        ),
        "formula": [
            "p(k) = h(k) / N",
            "CDF(k) = p(0) + p(1) + … + p(k)",
            "g ≈ 255 · CDF(f)",
        ],
        "variables": [
            ("h(k)", "número de píxeles con nivel de gris k (histograma)"),
            ("N", "total de píxeles de la imagen"),
            ("p(k)", "frecuencia relativa del nivel k"),
            ("CDF(k)", "distribución acumulada hasta el nivel k"),
            ("g", "nuevo nivel de gris asignado a los píxeles con f = k"),
        ],
        "pasos": [
            "Se calcula el histograma h(k) de toda la imagen.",
            "Se obtiene la frecuencia relativa p(k).",
            "Se acumula para obtener la CDF.",
            "Cada nivel de gris se reasigna según su valor de la CDF "
            "(fórmula conceptual).",
        ],
        "parametros": [
            "No tiene parámetros: el resultado depende solo del "
            "histograma de la imagen.",
        ],
        "ejemplo": [
            "Si el 50 % de los píxeles tiene f ≤ 60, entonces "
            "CDF(60) ≈ 0.5 y esos píxeles pasan a g ≈ 128.",
        ],
        "ventaja": "Es automática y aprovecha todo el rango de grises.",
        "limitacion": "Es global: puede amplificar el ruido y exagerar "
                      "zonas casi uniformes porque usa un único histograma "
                      "para toda la imagen.",
    },

    # --------------------------------------------------------
    "clahe": {
        "titulo": "Ecualización adaptativa (CLAHE)",
        "que_hace": (
            "Ecualiza el histograma por regiones y limita cuánto puede "
            "crecer el contraste. Realza detalles locales con menos "
            "amplificación de ruido que la ecualización global."
        ),
        "formula": [
            "g = 255 · CDF_recortada(f)  (en cada región)",
            "+ interpolación entre regiones vecinas",
        ],
        "variables": [
            ("f", "nivel de gris original del píxel"),
            ("CDF_recortada", "distribución acumulada del histograma de la "
                              "región, después de recortarlo"),
            ("g", "nivel de gris resultante"),
        ],
        "pasos": [
            "Se divide la imagen en regiones (TileGrid × TileGrid).",
            "Se calcula el histograma de cada región.",
            "Se recorta el histograma en el valor de ClipLimit.",
            "El exceso recortado se redistribuye entre todos los niveles.",
            "Se ecualiza cada región con su histograma recortado.",
            "Se interpola entre regiones vecinas para evitar bordes "
            "visibles.",
        ],
        "parametros": [
            "ClipLimit mayor: más contraste local, pero también más ruido.",
            "ClipLimit menor: resultado más suave y conservador.",
            "TileGrid mayor: regiones más pequeñas y efecto más local.",
            "TileGrid menor: regiones más grandes, efecto más parecido "
            "al global.",
            "El ClipLimit (0.5–10) se convierte para scikit-image "
            "(se divide entre 256); no se garantiza que el resultado sea "
            "exactamente igual al de OpenCV con los mismos números.",
        ],
        "ejemplo": [
            "TileGrid = 8 → la imagen se divide en 8 × 8 = 64 regiones, "
            "cada una con su propio histograma.",
        ],
        "ventaja": "Realza detalles locales (por ejemplo, tejidos o "
                   "estructuras óseas) manteniendo mejor control del ruido.",
        "limitacion": "Con ClipLimit alto o regiones muy pequeñas puede "
                      "amplificar ruido y crear un aspecto artificial.",
    },

    # --------------------------------------------------------
    "filtro": {
        "titulo": "Solo filtro",
        "que_hace": (
            "En este modo la imagen no recibe ajuste de brillo, contraste, "
            "gamma ni ecualización: solo se aplica el filtro elegido en "
            "«Filtro de imagen»."
        ),
        "formula": [
            "g = filtro(f)",
        ],
        "variables": [
            ("f", "imagen original"),
            ("g", "imagen filtrada"),
        ],
        "pasos": [
            "Se toma la imagen original sin ajustes previos.",
            "Se aplica el filtro seleccionado con su kernel.",
        ],
        "parametros": [
            "Los parámetros se ajustan en la tarjeta «Filtro de imagen».",
            "Con el filtro en «Ninguno» la imagen no cambia.",
        ],
        "ejemplo": [],
        "ventaja": "Permite ver el efecto de un filtro sin mezclarlo con "
                   "otros ajustes.",
        "limitacion": "Si no hay filtro seleccionado, el resultado es "
                      "igual a la imagen original.",
    },
}


# ============================================================
# FILTROS
# ============================================================

NOTA_FILTRO = (
    "El filtro se aplica después del método elegido en «Controles de "
    "procesamiento» (método → filtro). Con el método «Solo filtro» "
    "se aplica directamente sobre la imagen original."
)


FICHAS_FILTRO = {

    # --------------------------------------------------------
    "Ninguno": {
        "titulo": "Sin filtro",
        "que_hace": (
            "No se aplica ningún filtro: la imagen queda como la dejó "
            "el método de procesamiento elegido."
        ),
        "formula": ["g = f"],
        "variables": [
            ("f", "imagen después del método de procesamiento"),
            ("g", "imagen final (igual a f)"),
        ],
        "pasos": ["Se conserva la imagen sin cambios."],
        "parametros": ["Elige un filtro para ver su explicación y "
                       "ajustar su kernel."],
        "ejemplo": [],
        "ventaja": "Permite ver el efecto del método por separado.",
        "limitacion": "No suaviza ni resalta bordes.",
    },

    # --------------------------------------------------------
    "Gaussiano": {
        "titulo": "Filtro Gaussiano",
        "que_hace": (
            "Suaviza la imagen y reduce ruido reemplazando cada píxel por "
            "un promedio ponderado de su vecindad: los píxeles cercanos "
            "pesan más que los lejanos."
        ),
        "formula": [
            "w(x, y) = exp( −(x² + y²) / (2σ²) )",
            "g = Σ ( w · f ) / Σ w     (suma sobre la vecindad k × k)",
        ],
        "variables": [
            ("x, y", "distancia horizontal y vertical al píxel central"),
            ("σ (sigma)", "controla qué tan rápido bajan los pesos al "
                          "alejarse del centro"),
            ("k", "tamaño de la vecindad (ventana k × k)"),
            ("w", "peso de cada vecino"),
            ("f", "niveles de gris de la vecindad"),
            ("g", "nivel de gris resultante"),
        ],
        "pasos": [
            "Se centra una ventana k × k sobre cada píxel.",
            "Cada vecino recibe un peso gaussiano según su distancia.",
            "Se multiplican los niveles de gris por sus pesos y se suman.",
            "Se divide entre la suma de pesos y se asigna al píxel central.",
        ],
        "parametros": [
            "Kernel (3 a 15, impar): ventana más grande → más "
            "suavizado y más difuminado.",
            "En este programa σ no tiene slider: se calcula a partir "
            "del kernel con σ = 0.3 · ((k − 1)/2 − 1) + 0.8 "
            "(k = 3 → 0.8; k = 5 → 1.1).",
        ],
        "mascara": [
            "         1  [ 1  2  1 ]",
            "  M  =  ──  [ 2  4  2 ]",
            "        16  [ 1  2  1 ]",
        ],
        "mascara_nota": (
            "Es un ejemplo 3 × 3. La máscara real depende del kernel "
            "y de σ."
        ),
        "ejemplo": [
            "Vecindad 3 × 3:  [10 10 10]",
            "                 [10 100 10]   (píxel central = 100)",
            "                 [10 10 10]",
            "Con la máscara de ejemplo:",
            "Esquinas: 4 · (1·10) = 40   |   lados: 4 · (2·10) = 80",
            "Centro: 4 · 100 = 400",
            "g = (40 + 80 + 400) / 16 = 32.5   (el pico de 100 se suaviza)",
        ],
        "ventaja": "Reduce ruido de forma suave y uniforme.",
        "limitacion": "También difumina los bordes y detalles finos; "
                      "con kernels grandes la imagen pierde nitidez.",
    },

    # --------------------------------------------------------
    "Mediana": {
        "titulo": "Filtro de Mediana",
        "que_hace": (
            "Reemplaza cada píxel por la mediana de los valores de su "
            "vecindad. Sirve para eliminar ruido de puntos aislados "
            "(muy claros u oscuros) conservando mejor los bordes."
        ),
        "formula": [
            "g = mediana { f(q) : q en la vecindad k × k }",
        ],
        "variables": [
            ("f(q)", "niveles de gris de los píxeles de la vecindad"),
            ("k", "tamaño de la vecindad (ventana k × k)"),
            ("g", "nivel de gris resultante"),
        ],
        "pasos": [
            "Se centra una ventana k × k sobre cada píxel.",
            "Se ordenan de menor a mayor los valores de la vecindad.",
            "Se elige el valor central de la lista ordenada.",
            "Ese valor pasa a ser el nuevo nivel del píxel central.",
        ],
        "parametros": [
            "Kernel (3 a 9, impar): ventana más grande → elimina "
            "manchas de ruido más grandes, pero borra más detalle fino.",
        ],
        "mascara": [],
        "mascara_nota": (
            "No hay una matriz fija de pesos: el resultado sale de "
            "ordenar los valores, no de multiplicarlos por pesos."
        ),
        "ejemplo": [
            "Vecindad 3 × 3 (9 valores) ya ordenada:",
            "10, 10, 11, 11, 12, 12, 13, 14, 255",
            "Mediana (valor central) = 12",
            "El promedio habría dado ≈ 39: el valor 255 no afecta "
            "a la mediana.",
        ],
        "ventaja": "Elimina ruido impulsivo (puntos aislados) sin "
                   "arrastrar valores extremos.",
        "limitacion": "Con ventanas grandes borra detalles finos y puede "
                      "dar aspecto «acartonado».",
    },

    # --------------------------------------------------------
    "Bilateral": {
        "titulo": "Filtro Bilateral",
        "que_hace": (
            "Suaviza el ruido promediando vecinos, pero da menos peso a "
            "los que tienen una intensidad muy distinta a la del píxel "
            "central. Así intenta conservar los bordes."
        ),
        "formula": [
            "w = exp(−d² / 2σs²) · exp(−ΔI² / 2σc²)",
            "g = Σ ( w · f ) / Σ w     (suma sobre la vecindad)",
        ],
        "variables": [
            ("d", "distancia espacial entre el vecino y el píxel central"),
            ("ΔI", "diferencia de intensidad entre ambos"),
            ("σs (sigma_spatial)", "alcance espacial de los pesos"),
            ("σc (sigma_color)", "tolerancia a diferencias de intensidad"),
            ("w", "peso del vecino (se normaliza dividiendo entre Σ w)"),
            ("g", "nivel de gris resultante"),
        ],
        "pasos": [
            "Se centra una ventana sobre cada píxel.",
            "Cada vecino recibe un peso por cercanía (espacial).",
            "Ese peso se reduce si su intensidad difiere mucho (color).",
            "Se promedia con los pesos normalizados.",
        ],
        "parametros": [
            "Diámetro (3 a 15, impar): tamaño de la vecindad; más "
            "grande → más suavizado y más lento.",
            "σs se calcula como d / 2 (mínimo 1) y σc está fijo en 0.05 "
            "(imagen en escala 0–1, ≈ 13 niveles de gris): no tienen "
            "slider en este programa.",
        ],
        "mascara": [],
        "mascara_nota": (
            "La máscara efectiva depende de la imagen: cambia en cada "
            "píxel según las intensidades de sus vecinos, por eso no "
            "hay una matriz fija."
        ),
        "ejemplo": [
            "Un píxel junto a un borde: los vecinos del otro lado del "
            "borde tienen ΔI grande, su peso es casi 0 y el borde "
            "no se difumina.",
        ],
        "ventaja": "Reduce ruido en zonas uniformes y conserva mejor "
                   "los bordes que el gaussiano.",
        "limitacion": "Es más lento y preserva los bordes de forma "
                      "relativa: no los protege por completo.",
    },

    # --------------------------------------------------------
    "Sobel": {
        "titulo": "Filtro Sobel",
        "que_hace": (
            "Detecta bordes midiendo cuánto cambia el nivel de gris en "
            "horizontal y en vertical. El resultado es un mapa de bordes, "
            "no una versión «mejorada» de la radiografía."
        ),
        "formula": [
            "magnitud = √( Gx² + Gy² )",
        ],
        "variables": [
            ("Gx", "cambio horizontal (bordes verticales)"),
            ("Gy", "cambio vertical (bordes horizontales)"),
            ("magnitud", "intensidad del borde en ese píxel"),
        ],
        "pasos": [
            "Se aplica la máscara Gx sobre cada vecindad.",
            "Se aplica la máscara Gy sobre la misma vecindad.",
            "Se calcula la magnitud √(Gx² + Gy²).",
            "Se normaliza dividiendo entre el máximo y escalando a "
            "0–255 para poder visualizarla.",
        ],
        "parametros": [
            "Kernel (1, 3, 5 o 7): apertura del operador. 3 usa las "
            "máscaras de ejemplo; valores mayores suavizan más antes de "
            "derivar (bordes más gruesos y menos ruido); 1 usa solo "
            "la derivada simple [−1 0 1].",
        ],
        "mascara": [
            "       [−1  0  1 ]          [−1 −2 −1 ]",
            "  Gx = [−2  0  2 ]     Gy = [ 0  0  0 ]",
            "       [−1  0  1 ]          [ 1  2  1 ]",
        ],
        "mascara_nota": (
            "Son los ejemplos 3 × 3 (kernel = 3). El resultado se "
            "normaliza para visualizarlo."
        ),
        "ejemplo": [
            "Vecindad 3 × 3 con un borde vertical:",
            "[10 10 200]",
            "[10 10 200]",
            "[10 10 200]",
            "Gx = 190 + 380 + 190 = 760   |   Gy = 0",
            "magnitud = √(760² + 0²) = 760 (borde fuerte)",
        ],
        "ventaja": "Resalta bordes y contornos de forma simple y rápida.",
        "limitacion": "Es sensible al ruido y no conserva la apariencia "
                      "original de la radiografía.",
    },
}


# ============================================================
# HISTOGRAMA
# ============================================================

NOTA_HISTOGRAMA = (
    "El histograma se calcula con la imagen en escala de grises de 8 "
    "bits (256 niveles), antes y después del procesamiento."
)


FICHA_HISTOGRAMA = {
    "titulo": "Histograma de niveles de gris",
    "que_hace": (
        "Cuenta cuántos píxeles hay en cada nivel de gris, de 0 (negro) "
        "a 255 (blanco). Muestra cómo se distribuye la luminosidad de la "
        "radiografía y permite comparar la imagen original con la "
        "procesada."
    ),
    "formula": [
        "h(k) = número de píxeles con nivel de gris k     (k = 0 … 255)",
        "p(k) = h(k) / N",
    ],
    "variables": [
        ("k", "nivel de gris (eje horizontal)"),
        ("h(k)", "frecuencia: cuántos píxeles tienen ese nivel "
                 "(eje vertical)"),
        ("N", "total de píxeles de la imagen"),
        ("p(k)", "frecuencia relativa (proporción de píxeles)"),
    ],
    "titulo_pasos": "Cómo se construye",
    "pasos": [
        "Se recorre cada píxel de la imagen.",
        "Se suma 1 al nivel de gris que le corresponde (0 a 255).",
        "Se grafica el nivel en el eje X y la frecuencia en el eje Y, "
        "una curva para la imagen original y otra para la procesada.",
    ],
    "titulo_parametros": "Cómo interpretarlo",
    "parametros": [
        "Curva concentrada a la izquierda: imagen oscura; a la derecha: "
        "imagen clara.",
        "Curva estrecha: poco contraste; curva ancha: más contraste.",
        "Si toda la curva se desplaza de lado: cambió el brillo.",
        "Picos en 0 o en 255: hay píxeles saturados que perdieron "
        "información.",
        "Si la curva se ensancha y se aplana: la ecualización "
        "(GHE o CLAHE) está repartiendo mejor los grises.",
    ],
    "ejemplo": [
        "Brillo +50: toda la curva se mueve hacia la derecha y los "
        "píxeles que pasan de 255 se acumulan en el pico de 255.",
    ],
    "extra": [
        (
            "Estadísticas: desviación estándar y «contraste»",
            "En el módulo de análisis, el «contraste» global se calcula "
            "como la desviación estándar de los niveles de gris. Por eso "
            "ambos indicadores son el mismo valor, no dos mediciones "
            "independientes. Una desviación mayor corresponde a un "
            "histograma más ancho.",
        ),
    ],
    "ventaja": "Permite ver de un vistazo cómo cambió la distribución "
               "global de grises tras el procesamiento.",
    "limitacion": "No muestra dónde están los píxeles dentro de la imagen: "
                  "dos imágenes distintas pueden tener el mismo histograma.",
}
