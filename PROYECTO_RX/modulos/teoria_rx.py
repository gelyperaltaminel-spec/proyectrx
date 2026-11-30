"""
Módulo de Teoría y Física de Rayos X
Proyecto_RX - Integrante 2

Función pública:
    mostrar_teoria()

Secciones:
    1. Fundamentos de Rayos X
    2. Producción de Rayos X
    3. Tubo de Rayos X
    4. Parámetros
    5. Filtración
    6. Colimación
"""

from dash import html, dcc, Input, Output

from modulos.formulas_rx import seccion_formulas_produccion
from modulos.videos_educativos import bloque_videos


# ============================================================
# UTILIDADES DE DISEÑO
# ============================================================

def _tarjeta(titulo, contenido, icono=html.I(className="fa-solid fa-book")):
    """Crea una tarjeta educativa reutilizable."""

    return html.Div(
        [
            html.Div(
                [
                    html.Span(
                        icono,
                        className="teoria-card-icon"
                    ),
                    html.H3(
                        titulo,
                        className="teoria-card-title"
                    ),
                ],
                className="teoria-card-header",
            ),

            html.Div(
                contenido,
                className="teoria-card-body"
            ),
        ],
        className="teoria-card",
    )


def _imagen(nombre, alt):
    """
    Imagen servida por Dash desde assets/teoria/.

    Las imágenes se presentan dentro de una tarjeta visual
    para evitar que se estiren o desborden la interfaz.
    """

    return html.Div(
        [
            html.Img(
                src=f"/assets/teoria/{nombre}",
                alt=alt,
                style={
                    "display": "block",
                    "width": "100%",
                    "maxWidth": "100%",
                    "height": "auto",
                    "maxHeight": "330px",
                    "objectFit": "contain",
                    "borderRadius": "12px",
                },
            )
        ],
        className="teoria-imagen figura-rx",
        style={
            "width": "100%",
            "maxWidth": "100%",
            "display": "flex",
            "alignItems": "center",
            "justifyContent": "center",
            "overflow": "hidden",
            "backgroundColor": "rgb(252, 244, 235)",
            "border": "1px solid #9CC9B4",
            "borderRadius": "14px",
            "padding": "10px",
            "boxSizing": "border-box",
        },
    )


def _flujo(pasos):
    """
    Flujo horizontal con estilos INLINE.
    No depende de menu.css ni de teoria.css.
    """

    elementos = []

    for i, paso in enumerate(pasos):

        elementos.append(
            html.Div(
                paso,
                style={
                    "flex": "1 1 0",
                    "minWidth": "0",
                    "width": "auto",
                    "height": "58px",
                    "display": "flex",
                    "alignItems": "center",
                    "justifyContent": "center",
                    "padding": "6px 4px",
                    "boxSizing": "border-box",
                    "backgroundColor": "#1E3A31",
                    "color": "#FFFFFF",
                    "border": "1px solid #2F6B57",
                    "borderRadius": "11px",
                    "fontFamily": "'Lora', Georgia, serif",
                    "fontSize": "10px",
                    "fontWeight": "700",
                    "lineHeight": "1.15",
                    "textAlign": "center",
                    "whiteSpace": "normal",
                    "overflow": "hidden",
                    "overflowWrap": "break-word",
                },
            )
        )

        if i < len(pasos) - 1:
            elementos.append(
                html.Div(
                    "→",
                    style={
                        "flex": "0 0 22px",
                        "width": "22px",
                        "minWidth": "22px",
                        "height": "58px",
                        "display": "flex",
                        "alignItems": "center",
                        "justifyContent": "center",
                        "boxSizing": "border-box",
                        "color": "#2F6B57",
                        "fontFamily": "'Lora', Georgia, serif",
                        "fontSize": "18px",
                        "fontWeight": "700",
                        "lineHeight": "1",
                        "textAlign": "center",
                    },
                )
            )

    return html.Div(
        elementos,
        style={
            "display": "flex",
            "flexDirection": "row",
            "flexWrap": "nowrap",
            "alignItems": "center",
            "width": "100%",
            "maxWidth": "100%",
            "minWidth": "0",
            "height": "92px",
            "gap": "5px",
            "padding": "16px 10px",
            "margin": "24px 0 30px 0",
            "boxSizing": "border-box",
            "overflow": "hidden",
            "backgroundColor": "rgb(255, 251, 247)",
            "border": "1px solid #9CC9B4",
            "borderRadius": "18px",
        },
    )



# ============================================================
# SECCIÓN 1 — FUNDAMENTOS
# ============================================================

def seccion_fundamentos():

    return html.Div(
        [
            # --------------------------------------------------------
            # ENCABEZADO
            # --------------------------------------------------------
            html.Div(
                [
                    html.Div(
                        [
                            html.Div(
                                "CONCEPTO ESENCIAL",
                                style={
                                    "fontSize": "11px",
                                    "fontWeight": "700",
                                    "letterSpacing": "1.8px",
                                    "color": "#2F6B57",
                                    "marginBottom": "8px",
                                },
                            ),
                            html.H2(
                                "¿Qué son los Rayos X?",
                                className="teoria-section-title",
                                style={
                                    "marginBottom": "10px",
                                },
                            ),
                            html.P(
                                "Los Rayos X son una forma de radiación "
                                "electromagnética. Son ondas de energía "
                                "electromagnética de alta energía y forman "
                                "parte de la radiación ionizante.",
                                className="teoria-intro",
                                style={
                                    "marginBottom": "0",
                                    "maxWidth": "820px",
                                },
                            ),
                        ],
                    ),
                ],
                style={
                    "marginBottom": "22px",
                },
            ),

            # --------------------------------------------------------
            # BLOQUE VISUAL PRINCIPAL
            # --------------------------------------------------------
            html.Div(
                [
                    html.Div(
                        [
                            html.Div(
                                "01 · UNA VENTANA AL INTERIOR DEL CUERPO",
                                style={
                                    "fontSize": "10px",
                                    "fontWeight": "700",
                                    "letterSpacing": "1.4px",
                                    "color": "#2F6B57",
                                    "marginBottom": "12px",
                                },
                            ),
                            html.H3(
                                "La radiografía permite ver lo que el ojo no puede.",
                                style={
                                    "margin": "0 0 14px 0",
                                    "fontSize": "25px",
                                    "lineHeight": "1.25",
                                    "fontWeight": "700",
                                    "color": "#1E3A31",
                                },
                            ),
                            html.P(
                                "La imagen radiográfica se forma porque los "
                                "tejidos del cuerpo atenúan los Rayos X de "
                                "manera diferente al atravesarlos.",
                                style={
                                    "margin": "0 0 18px 0",
                                    "fontSize": "14px",
                                    "lineHeight": "1.7",
                                    "color": "#2F6B57",
                                },
                            ),
                            html.Div(
                                [
                                    html.Span(
                                        "RADIOGRAFÍA",
                                        style={
                                            "fontSize": "10px",
                                            "fontWeight": "700",
                                            "letterSpacing": "1px",
                                            "color": "#FFFFFF",
                                            "backgroundColor": "#1E3A31",
                                            "padding": "7px 10px",
                                            "borderRadius": "999px",
                                        },
                                    ),
                                    html.Span(
                                        "Atenuación → contraste → imagen",
                                        style={
                                            "fontSize": "12px",
                                            "color": "#1E3A31",
                                            "marginLeft": "10px",
                                        },
                                    ),
                                ],
                                style={
                                    "display": "flex",
                                    "alignItems": "center",
                                    "flexWrap": "wrap",
                                    "gap": "4px",
                                },
                            ),
                        ],
                        style={
                            "flex": "1 1 48%",
                            "minWidth": "280px",
                            "padding": "28px 30px",
                            "boxSizing": "border-box",
                        },
                    ),

                    html.Div(
                        [
                            _imagen(
                                "rayos_x_intro.jpg",
                                "Imagen introductoria sobre Rayos X y radiografía",
                            )
                        ],
                        style={
                            "flex": "1 1 42%",
                            "minWidth": "280px",
                            "padding": "18px",
                            "boxSizing": "border-box",
                        },
                    ),
                ],
                style={
                    "display": "flex",
                    "flexWrap": "wrap",
                    "alignItems": "center",
                    "gap": "8px",
                    "background": "linear-gradient(135deg, rgb(255, 255, 255) 0%, rgb(234 224 210) 100%)",
                    "border": "1px solid #9CC9B4",
                    "borderRadius": "18px",
                    "overflow": "hidden",
                    "marginBottom": "30px",
                    "boxShadow": "0 10px 24px rgba(0,0,0,0.16)",
                },
            ),

            # --------------------------------------------------------
            # CONCEPTOS CLAVE
            # --------------------------------------------------------
            html.Div(
                [
                    html.Div(
                        [
                            html.H3(
                                "Conceptos clave",
                                style={
                                    "margin": "0",
                                    "fontSize": "21px",
                                    "color": "#1E3A31",
                                },
                            ),
                            html.P(
                                "Las cuatro ideas que debes dominar antes de avanzar.",
                                style={
                                    "margin": "5px 0 0 0",
                                    "fontSize": "13px",
                                    "color": "#2F6B57",
                                },
                            ),
                        ],
                        style={
                            "marginBottom": "16px",
                        },
                    ),

                    html.Div(
                        [
                            _tarjeta(
                                "Naturaleza",
                                [
                                    html.P(
                                        (
                                            "Son ondas electromagnéticas de muy alta frecuencia (≈3×10¹⁶ a 3×10¹⁹ Hz). En "
                                            "radiodiagnóstico se usan fotones de 20 a 150 keV."
                                        )
                                    ),
                                    html.P(
                                        "Son fotones: no tienen masa ni carga, viajan a c = 3×10⁸ m/s y no se desvían con campos eléctricos ni magnéticos."
                                    ),
                                ],
                                "01",
                            ),
                            _tarjeta(
                                "Características",
                                [
                                    html.P(
                                        "Presentan longitudes de onda muy cortas "
                                        "y frecuencias mayores que las de la luz visible."
                                    ),
                                    html.P(
                                        (
                                            "Su longitud de onda va de ~0,01 a 10 nm; en diagnóstico, de ~0,01 a 0,06 nm. Se "
                                            "relaciona con la energía mediante E[keV] = 1,24 / λ[nm]."
                                        )
                                    ),
                                ],
                                "02",
                            ),
                            _tarjeta(
                                "Radiación ionizante",
                                [
                                    html.P(
                                        (
                                            "Ionizar exige superar la energía de enlace del electrón (13,6 eV en el hidrógeno; "
                                            "decenas de eV en los tejidos). Un fotón de 50 keV puede desencadenar miles de "
                                            "ionizaciones."
                                        )                                   ),
                                    html.P(
                                        (
                                            "Esa ionización puede dañar el ADN de forma directa o mediante radicales libres; por eso "
                                            "la dosis se mide (Gy, Sv) y se aplica el principio ALARA."
                                        )                                    ),
                                ],
                                "03",
                            ),
                            _tarjeta(
                                "Aplicaciones médicas",
                                [
                                    html.P(
                                        (
                                            "La imagen existe porque cada tejido atenúa distinto: aire < grasa < tejido blando < "
                                            "hueso. Esa diferencia de atenuación es el contraste radiográfico."
                                        )
                                    ),
                                    html.P(
                                        "Entre las aplicaciones están la radiografía "
                                        "de proyección y la tomografía computarizada (TC)."
                                    ),
                                ],
                                "04",
                            ),
                        ],
                        className="teoria-grid",
                    ),
                ],
                style={
                    "marginBottom": "30px",
                },
            ),

            # --------------------------------------------------------
            # APOYO VISUAL
            # --------------------------------------------------------
            html.Div(
                [
                    html.Div(
                        [
                            html.Div(
                                "02 · UBICACIÓN EN EL ESPECTRO",
                                style={
                                    "fontSize": "10px",
                                    "fontWeight": "700",
                                    "letterSpacing": "1.3px",
                                    "color": "#2F6B57",
                                    "marginBottom": "8px",
                                },
                            ),
                            html.H3(
                                "¿Dónde se encuentran los Rayos X?",
                                style={
                                    "margin": "0 0 10px 0",
                                    "fontSize": "20px",
                                    "color": "#1E3A31",
                                },
                            ),
                            html.P(
                                "Los Rayos X forman parte del espectro electromagnético. "
                                "Se encuentran entre la radiación ultravioleta y los rayos gamma, "
                                "en una región de longitudes de onda muy cortas y frecuencias elevadas.",
                                style={
                                    "margin": "0 0 14px 0",
                                    "fontSize": "13px",
                                    "lineHeight": "1.65",
                                    "color": "#2F6B57",
                                },
                            ),
                            _imagen(
                                "espectro_electromagnetico.jpg",
                                "Espectro electromagnético y región de Rayos X",
                            ),
                            html.Div(
                                [
                                    html.Div(
                                        [
                                            html.Span(
                                                "01",
                                                style={
                                                    "fontWeight": "800",
                                                    "color": "#1E3A31",
                                                    "backgroundColor": "rgb(252, 244, 235)",
                                                    "borderRadius": "8px",
                                                    "padding": "5px 8px",
                                                    "fontSize": "10px",
                                                },
                                            ),
                                            html.Span(
                                                "Mayor frecuencia → mayor energía",
                                                style={
                                                    "fontWeight": "700",
                                                    "color": "#1E3A31",
                                                    "fontSize": "12px",
                                                },
                                            ),
                                        ],
                                        style={
                                            "display": "flex",
                                            "alignItems": "center",
                                            "gap": "9px",
                                            "marginBottom": "7px",
                                        },
                                    ),
                                    html.P(
                                        "En el espectro, al disminuir la longitud de onda "
                                        "aumentan la frecuencia y la energía de la radiación.",
                                        style={
                                            "margin": "0",
                                            "fontSize": "12px",
                                            "lineHeight": "1.55",
                                            "color": "#2F6B57",
                                        },
                                    ),
                                ],
                                style={
                                    "marginTop": "12px",
                                    "padding": "12px 13px",
                                    "backgroundColor": "rgb(252, 244, 235)",
                                    "borderRadius": "11px",
                                    "border": "1px solid #9CC9B4",
                                },
                            ),
                        ],
                        style={
                            "flex": "1 1 52%",
                            "minWidth": "300px",
                            "padding": "22px",
                            "boxSizing": "border-box",
                            "backgroundColor": "rgb(255, 251, 247)",
                            "border": "1px solid #9CC9B4",
                            "borderRadius": "16px",
                        },
                    ),

                    html.Div(
                        [
                            html.Div(
                                "03 · IONIZACIÓN",
                                style={
                                    "fontSize": "10px",
                                    "fontWeight": "700",
                                    "letterSpacing": "1.3px",
                                    "color": "#2F6B57",
                                    "marginBottom": "8px",
                                },
                            ),
                            html.H3(
                                "¿Por qué son ionizantes?",
                                style={
                                    "margin": "0 0 10px 0",
                                    "fontSize": "20px",
                                    "color": "#1E3A31",
                                },
                            ),
                            html.P(
                                "Una radiación es ionizante cuando tiene suficiente energía "
                                "para arrancar un electrón de un átomo. En este proceso se "
                                "forma un electrón libre y el átomo que perdió el electrón queda ionizado.",
                                style={
                                    "margin": "0 0 14px 0",
                                    "fontSize": "13px",
                                    "lineHeight": "1.65",
                                    "color": "#2F6B57",
                                },
                            ),
                            _imagen(
                                "radiacion_ionizante.jpg",
                                "Representación de la radiación ionizante",
                            ),
                            html.Div(
                                [
                                    html.Div(
                                        [
                                            html.Span(
                                                "02",
                                                style={
                                                    "fontWeight": "800",
                                                    "color": "#1E3A31",
                                                    "backgroundColor": "rgb(252, 244, 235)",
                                                    "borderRadius": "8px",
                                                    "padding": "5px 8px",
                                                    "fontSize": "10px",
                                                },
                                            ),
                                            html.Span(
                                                "Fotón de Rayos X → átomo → ionización",
                                                style={
                                                    "fontWeight": "700",
                                                    "color": "#1E3A31",
                                                    "fontSize": "12px",
                                                },
                                            ),
                                        ],
                                        style={
                                            "display": "flex",
                                            "alignItems": "center",
                                            "gap": "9px",
                                            "marginBottom": "7px",
                                        },
                                    ),
                                    html.P(
                                        "El fotón transfiere energía al átomo y puede expulsar "
                                        "un electrón. Por eso los Rayos X deben utilizarse con protección radiológica.",
                                        style={
                                            "margin": "0",
                                            "fontSize": "12px",
                                            "lineHeight": "1.55",
                                            "color": "#2F6B57",
                                        },
                                    ),
                                ],
                                style={
                                    "marginTop": "12px",
                                    "padding": "12px 13px",
                                    "backgroundColor": "rgb(252, 244, 235)",
                                    "borderRadius": "11px",
                                    "border": "1px solid #9CC9B4",
                                },
                            ),
                        ],
                        style={
                            "flex": "1 1 42%",
                            "minWidth": "280px",
                            "padding": "22px",
                            "boxSizing": "border-box",
                            "backgroundColor": "rgb(255, 251, 247)",
                            "border": "1px solid #9CC9B4",
                            "borderRadius": "16px",
                        },
                    ),
                ],
                style={
                    "display": "flex",
                    "flexWrap": "wrap",
                    "gap": "16px",
                    "marginBottom": "30px",
                },
            ),

            # --------------------------------------------------------
            # DATOS RÁPIDOS
            # --------------------------------------------------------
            html.Div(
                [
                    html.Div(
                        [
                            html.Span(
                                "0,01–10 nm",
                                className="teoria-indicator-value"
                            ),
                            html.Span(
                                "longitud de onda aproximada",
                                className="teoria-indicator-label"
                            ),
                        ],
                        className="teoria-indicator",
                    ),
                    html.Div(
                        [
                            html.Span(
                                "3 × 10¹⁶–3 × 10¹⁹ Hz",
                                className="teoria-indicator-value"
                            ),
                            html.Span(
                                "frecuencia aproximada",
                                className="teoria-indicator-label"
                            ),
                        ],
                        className="teoria-indicator",
                    ),
                    html.Div(
                        [
                            html.Span(
                                "100 eV–100 keV",
                                className="teoria-indicator-value"
                            ),
                            html.Span(
                                "rango de energía indicado",
                                className="teoria-indicator-label"
                            ),
                        ],
                        className="teoria-indicator",
                    ),
                ],
                className="teoria-indicators",
            ),
        ],
        className="teoria-section",
        style={
            "paddingBottom": "20px",
        },
    )


# ============================================================
# SECCIÓN 2 — PRODUCCIÓN DE RAYOS X
# ============================================================

def seccion_produccion():

    return html.Div(
        [

            html.H2(
                [html.I(className="fa-solid fa-bolt", style={"marginRight": "8px"}), "Producción de Rayos X"],
                className="teoria-section-title"
            ),

            html.P(
                "El tubo de Rayos X produce radiación al acelerar electrones "
                "desde el cátodo hacia el ánodo mediante una diferencia de "
                "potencial elevada. Al llegar al objetivo, los electrones "
                "transfieren energía y se producen Rayos X.",
                className="teoria-intro",
            ),

            _flujo(
                [
                    "Cátodo ",
                    "Emisión de electrones",
                    "Aceleración",
                    "Ánodo",
                    "Interacción con el blanco",
                    "Producción de Rayos X",
                ]
            ),

            html.Div(
                [

                    _tarjeta(
                        "Cátodo",
                        [
                            html.P(
                                "Es el electrodo negativo: un filamento de tungsteno (Z = 74, funde a 3 410 °C) alojado en una copa de enfoque que concentra los electrones hacia el ánodo."
                            ),

                            html.P(
                                "Contiene un filamento de tungsteno. "
                                "Cuando circula corriente, el filamento "
                                "se calienta y libera electrones mediante "
                                "emisión termoiónica."
                            ),
                        ],
                        html.I(className="fa-solid fa-minus"),
                    ),

                    _tarjeta(
                        "Ánodo y blanco",
                        [
                            html.P(
                                "Es el electrodo positivo. El blanco es de tungsteno-renio: su alto número atómico aumenta la eficiencia de producción y soporta altas temperaturas."
                            ),

                            html.P(
                                (
                                    "Los electrones llegan con energía cinética E = e·V (100 kVp → 100 keV) y la depositan en"
                                    " pocos micrómetros del blanco."
                                )                            ),
                        ],
                        html.I(className="fa-solid fa-plus"),
                    ),

                    _tarjeta(
                        "Bremsstrahlung",
                        [
                            html.P(
                                "Se produce cuando un electrón energético "
                                "interactúa con el núcleo y se desacelera."
                            ),

                            html.P(
                                (
                                    "La energía perdida sale como fotón. Como el frenado puede ser parcial o total, el "
                                    "espectro es CONTINUO desde 0 hasta E_máx = kVp (ley de Kramers). Es ~80–90 % del haz."
                                )                            ),
                        ],
                        html.I(className="fa-solid fa-burst"),
                    ),

                    _tarjeta(
                        "Radiación característica",
                        [
                            html.P(
                                "Se produce cuando un electrón incidente "
                                "expulsa un electrón de una capa interna del átomo."
                            ),

                            html.P(
                                (
                                    "Un electrón de una capa superior ocupa la vacante y emite un fotón de energía fija, "
                                    "igual a la diferencia de enlaces (Kα del tungsteno ≈ 59 keV). Solo aparece si el kVp "
                                    "supera 69,5 kV."
                                )                          ),
                        ],
                        html.I(className="fa-solid fa-wand-magic-sparkles"),
                    ),

                ],
                className="teoria-grid",
            ),

            html.Div(
                [
                    html.Div(
                        [
                            html.H3(
                                "¿Qué ocurre dentro del tubo?",
                                style={
                                    "margin": "0 0 9px 0",
                                    "fontSize": "20px",
                                    "color": "#1E3A31",
                                },
                            ),
                            html.P(
                                "El esquema resume el recorrido de los electrones: "
                                "se liberan en el cátodo, se aceleran por la diferencia "
                                "de potencial y llegan al blanco del ánodo. Allí su "
                                "interacción con el material transforma parte de su "
                                "energía en radiación de Rayos X.",
                                style={
                                    "margin": "0",
                                    "fontSize": "13px",
                                    "lineHeight": "1.65",
                                    "color": "#2F6B57",
                                },
                            ),
                        ],
                        style={
                            "padding": "15px 17px",
                            "marginBottom": "12px",
                            "backgroundColor": "rgb(255, 251, 247)",
                            "border": "1px solid #9CC9B4",
                            "borderRadius": "12px",
                        },
                    ),
                    _imagen(
                        "produccion_rx.jpg",
                        "Producción de Rayos X"
                    ),
                    html.P(
                        "En la imagen, identifica el sentido del movimiento de "
                        "los electrones y relaciona cada etapa con el proceso "
                        "descrito en las tarjetas anteriores.",
                        style={
                            "margin": "10px 4px 0 4px",
                            "fontSize": "12px",
                            "lineHeight": "1.55",
                            "textAlign": "center",
                            "color": "#2F6B57",
                        },
                    ),
                ],
                className="teoria-image-single",
            ),

            html.Div(
                [

                    html.Div(
                        [
                            html.Span(
                                "Bremsstrahlung",
                                className="teoria-formula-symbol"
                            ),

                            html.Span(
                                "→",
                                className="teoria-formula-arrow"
                            ),

                            html.Span(
                                "espectro continuo",
                                className="teoria-formula-text"
                            ),
                        ],
                        className="teoria-formula-card",
                    ),

                    html.Div(
                        [
                            html.Span(
                                "Característica",
                                className="teoria-formula-symbol"
                            ),

                            html.Span(
                                "→",
                                className="teoria-formula-arrow"
                            ),

                            html.Span(
                                "energías específicas",
                                className="teoria-formula-text"
                            ),
                        ],
                        className="teoria-formula-card",
                    ),

                ],
                className="teoria-formulas",
            ),

        ],
        className="teoria-section",
    )


# ============================================================
# SECCIÓN 3 — TUBO DE RAYOS X
# ============================================================

def seccion_tubo():

    return html.Div(
        [

            html.H2(
                [html.I(className="fa-solid fa-microscope", style={"marginRight": "8px"}), "Tubo de Rayos X"],
                className="teoria-section-title"
            ),

            html.P(
                "El tubo de Rayos X contiene los elementos necesarios para "
                "producir radiación mediante la aceleración de electrones "
                "desde el cátodo hacia el ánodo.",
                className="teoria-intro",
            ),

            html.Div(
                [

                    _tarjeta(
                        "Cátodo",
                        [
                            html.P(
                                "Es el electrodo negativo."
                            ),

                            html.P(
                                "Contiene el filamento que libera electrones "
                                "por emisión termoiónica."
                            ),
                        ],
                        html.I(className="fa-solid fa-minus"),
                    ),

                    _tarjeta(
                        "Ánodo",
                        [
                            html.P(
                                "Es el electrodo positivo."
                            ),

                            html.P(
                                "Recibe los electrones acelerados y contiene "
                                "el blanco donde se producen los Rayos X."
                            ),
                        ],
                        html.I(className="fa-solid fa-plus"),
                    ),

                    _tarjeta(
                        "Blanco",
                        [
                            html.P(
                                (
                                    "Es el área focal. Por el principio de línea-foco (ánodo inclinado 6°–17°) el foco "
                                    "efectivo que «ve» el paciente es mucho menor que el real: más nitidez sin sobrecalentar."
                                )
                            ),

                            html.P(
                                (
                                    "Solo ~1 % de la energía se convierte en Rayos X; ~99 % es calor, el principal límite del"
                                    " tubo."
                                )
                            ),
                        ],
                        html.I(className="fa-solid fa-bullseye"),
                    ),

                    _tarjeta(
                        "Vacío",
                        [
                            html.P(
                                "La ampolla (vidrio o metal) se mantiene al alto vacío."
                            ),

                            html.P(
                                "Esto permite que los electrones se desplacen "
                                "desde el cátodo hacia el ánodo sin colisiones "
                                "con moléculas de aire."
                            ),
                        ],
                        html.I(className="fa-regular fa-circle"),
                    ),

                    _tarjeta(
                        "Ventana",
                        [
                            html.P(
                                "Es la zona por donde sale el haz útil "
                                "de Rayos X."
                            ),

                            html.P(
                                "Permite la salida de la radiación producida "
                                "en el interior del tubo."
                            ),
                        ],
                        html.I(className="fa-solid fa-window-maximize"),
                    ),

                    _tarjeta(
                        "Ánodo rotatorio",
                        [
                            html.P(
                                "El ánodo gira para evitar que el área objetivo "
                                "se sobrecaliente."
                            ),

                            html.P(
                                (
                                    "Gira a ~3 400 rpm (hasta ~10 000 rpm en tubos de alta velocidad) y reparte el calor en "
                                    "una pista anular mucho mayor que el foco."
                                )                           ),
                        ],
                        html.I(className="fa-solid fa-rotate"),
                    ),

                ],
                className="teoria-grid",
            ),

            html.Div(
                [
                    html.Div(
                        [
                            html.H3(
                                "¿Cómo leer el esquema del tubo?",
                                style={
                                    "margin": "0 0 9px 0",
                                    "fontSize": "20px",
                                    "color": "#1E3A31",
                                },
                            ),
                            html.P(
                                "El dibujo permite ubicar los componentes que "
                                "participan en la producción del haz. El cátodo "
                                "contiene el filamento; el ánodo incorpora el disco "
                                "o blanco; el vacío facilita el desplazamiento de "
                                "los electrones y la ventana permite la salida del "
                                "haz útil.",
                                style={
                                    "margin": "0",
                                    "fontSize": "13px",
                                    "lineHeight": "1.65",
                                    "color": "#2F6B57",
                                },
                            ),
                        ],
                        style={
                            "padding": "15px 17px",
                            "marginBottom": "12px",
                            "backgroundColor": "rgb(255, 251, 247)",
                            "border": "1px solid #9CC9B4",
                            "borderRadius": "12px",
                        },
                    ),
                    _imagen(
                        "tubo_rx.jpg",
                        "Esquema del tubo de Rayos X"
                    ),
                    html.Div(
                        [
                            html.Div(
                                "CÁTODO",
                                style={
                                    "fontWeight": "800",
                                    "color": "#1E3A31",
                                    "fontSize": "11px",
                                },
                            ),
                            html.P(
                                "Filamento → emisión termoiónica de electrones.",
                                style={
                                    "margin": "4px 0 0 0",
                                    "fontSize": "12px",
                                    "color": "#2F6B57",
                                },
                            ),
                            html.Div(
                                "ÁNODO",
                                style={
                                    "marginTop": "9px",
                                    "fontWeight": "800",
                                    "color": "#1E3A31",
                                    "fontSize": "11px",
                                },
                            ),
                            html.P(
                                "Blanco → interacción de los electrones y producción de Rayos X.",
                                style={
                                    "margin": "4px 0 0 0",
                                    "fontSize": "12px",
                                    "color": "#2F6B57",
                                },
                            ),
                        ],
                        style={
                            "marginTop": "12px",
                            "padding": "12px 14px",
                            "backgroundColor": "rgb(255, 251, 247)",
                            "border": "1px solid #9CC9B4",
                            "borderRadius": "11px",
                        },
                    ),
                ],
                className="teoria-image-single",
            ),

            html.Div(
                [

                    html.Div(
                        [
                            html.Span(
                                "≈ 1 %",
                                className="teoria-indicator-value"
                            ),

                            html.Span(
                                "de la energía depositada se convierte en Rayos X",
                                className="teoria-indicator-label"
                            ),
                        ],
                        className="teoria-indicator",
                    ),

                    html.Div(
                        [
                            html.Span(
                                "≈ 99 %",
                                className="teoria-indicator-value"
                            ),

                            html.Span(
                                "se convierte en calor",
                                className="teoria-indicator-label"
                            ),
                        ],
                        className="teoria-indicator",
                    ),

                ],
                className="teoria-indicators",
            ),

        ],
        className="teoria-section",
    )


# ============================================================
# SECCIÓN 4 — PARÁMETROS
# ============================================================

def seccion_parametros():

    return html.Div(
        [

            html.H2(
                [html.I(className="fa-solid fa-sliders", style={"marginRight": "8px"}), "Parámetros de exposición"],
                className="teoria-section-title"
            ),

            html.P(
                "Los parámetros contemplados para esta sección son kVp, mA, "
                "tiempo y mAs. Controlan las condiciones de funcionamiento "
                "del tubo y la exposición.",
                className="teoria-intro",
            ),

            html.Div(
                [

                    _tarjeta(
                        "kVp — Kilovoltaje pico",
                        [
                            html.P(
                                "Es el kilovoltaje pico aplicado entre el "
                                "ánodo y el cátodo."
                            ),

                            html.P(
                                "El voltaje del tubo determina la energía "
                                "máxima de los fotones de Rayos X."
                            ),

                            html.P(
                                (
                                    "Ejemplo: 100 kVp → fotones de hasta 100 keV; la energía media del haz es de un tercio a "
                                    "la mitad del kVp. La intensidad crece aproximadamente con kVp²."
                                )                         ),
                        ],
                        html.I(className="fa-solid fa-bolt"),
                    ),

                    _tarjeta(
                        "mA — Corriente del tubo",
                        [
                            html.P(
                                "La corriente (mA) es el número de electrones por segundo que cruzan el tubo: 1 mA ≈ 6,24×10¹⁵ electrones/s."
                            ),

                            html.P(
                                "La corriente del filamento controla la "
                                "corriente del tubo al controlar el número "
                                "de electrones liberados."
                            ),
                        ],
                        html.I(className="fa-solid fa-battery-three-quarters"),
                    ),

                    _tarjeta(
                        "Tiempo",
                        [
                            html.P(
                                "La exposición global depende de la duración "
                                "durante la cual se aplica el voltaje del tubo."
                            ),

                            html.P(
                                "El tiempo puede ser controlado mediante un "
                                "temporizador o un control automático de "
                                "exposición (AEC)."
                            ),
                        ],
                        "⏱️",
                    ),

                    _tarjeta(
                        "mAs",
                        [
                            html.P(
                                (
                                    "Es la carga total que atraviesa el tubo: fija la CANTIDAD de fotones, y con ella la "
                                    "densidad, el ruido (SNR ∝ √mAs) y la dosis, que es proporcional a los mAs."
                                )                            ),

                            html.P(
                                "Se calcula mediante la relación:"
                            ),

                            html.P(
                                "mAs = mA × s"
                            ),
                        ],
                        html.I(className="fa-solid fa-ruler-combined"),
                    ),

                ],
                className="teoria-grid",
            ),

            html.Div(
                [

                    html.Div(
                        [
                            html.Span(
                                "kVp",
                                className="teoria-formula-symbol"
                            ),

                            html.Span(
                                "→",
                                className="teoria-formula-arrow"
                            ),

                            html.Span(
                                "energía máxima del fotón",
                                className="teoria-formula-text"
                            ),
                        ],
                        className="teoria-formula-card",
                    ),

                    html.Div(
                        [
                            html.Span(
                                "mA",
                                className="teoria-formula-symbol"
                            ),

                            html.Span(
                                "×",
                                className="teoria-formula-arrow"
                            ),

                            html.Span(
                                "s",
                                className="teoria-formula-symbol"
                            ),

                            html.Span(
                                "=",
                                className="teoria-formula-arrow"
                            ),

                            html.Span(
                                "mAs",
                                className="teoria-formula-symbol"
                            ),
                        ],
                        className="teoria-formula-card",
                    ),

                ],
                className="teoria-formulas",
            ),

            html.Div(
                [

                    html.Div(
                        [
                            html.H3(
                                [html.I(className="fa-solid fa-lightbulb", style={"marginRight": "8px"}), "Ejemplo interactivo"],
                                style={
                                    "margin": "0 0 10px 0",
                                    "fontSize": "24px",
                                    "fontWeight": "800",
                                    "color": "#1E3A31",
                                },
                            ),

                            html.P(
                                "Modifica los valores para observar cómo cambia "
                                "el producto corriente × tiempo.",
                                style={
                                    "margin": "0",
                                    "fontSize": "15px",
                                    "lineHeight": "1.6",
                                    "color": "#1E3A31",
                                },
                            ),
                        ],
                        style={
                            "marginBottom": "22px",
                        },
                    ),

                    html.Div(
                        [

                            # ---------------- CORRIENTE ----------------
                            html.Div(
                                [
                                    html.Div(
                                        [
                                            html.Div(
                                                [
                                                    html.Div(
                                                        "Corriente (mA)",
                                                        style={
                                                            "fontSize": "18px",
                                                            "fontWeight": "700",
                                                            "color": "#1E3A31",
                                                        },
                                                    ),
                                                    html.Div(
                                                        "Rango típico en radiografía: 50 – 400 mA",
                                                        style={
                                                            "fontSize": "12px",
                                                            "color": "#2F6B57",
                                                            "marginTop": "5px",
                                                        },
                                                    ),
                                                ],
                                                style={
                                                    "flex": "1",
                                                },
                                            ),

                                            html.Div(
                                                [
                                                    html.Span(
                                                        "100",
                                                        id="teoria-ma-output",
                                                        style={
                                                            "display": "flex",
                                                            "alignItems": "center",
                                                            "justifyContent": "center",
                                                            "minWidth": "78px",
                                                            "height": "58px",
                                                            "padding": "0 10px",
                                                            "boxSizing": "border-box",
                                                            "backgroundColor": "#1E3A31",
                                                            "color": "#FFFFFF",
                                                            "border": "1px solid #2F6B57",
                                                            "borderRadius": "9px",
                                                            "fontSize": "22px",
                                                            "fontWeight": "800",
                                                        },
                                                    ),
                                                ],
                                                style={
                                                    "marginLeft": "15px",
                                                },
                                            ),
                                        ],
                                        style={
                                            "display": "flex",
                                            "alignItems": "center",
                                            "marginBottom": "13px",
                                        },
                                    ),

                                    dcc.Slider(
                                        id="teoria-ma-slider",
                                        min=50,
                                        max=400,
                                        step=10,
                                        value=100,
                                        marks={
                                            50: {
                                                "label": "50",
                                                "style": {
                                                    "color": "#1E3A31",
                                                    "fontWeight": "600",
                                                },
                                            },
                                            100: {
                                                "label": "100",
                                                "style": {
                                                    "color": "#1E3A31",
                                                    "fontWeight": "600",
                                                },
                                            },
                                            200: {
                                                "label": "200",
                                                "style": {
                                                    "color": "#1E3A31",
                                                    "fontWeight": "600",
                                                },
                                            },
                                            300: {
                                                "label": "300",
                                                "style": {
                                                    "color": "#1E3A31",
                                                    "fontWeight": "600",
                                                },
                                            },
                                            400: {
                                                "label": "400",
                                                "style": {
                                                    "color": "#1E3A31",
                                                    "fontWeight": "600",
                                                },
                                            },
                                        },
                                    ),

                                    html.Div(
                                        "mA",
                                        style={
                                            "marginTop": "10px",
                                            "textAlign": "right",
                                            "fontSize": "12px",
                                            "fontWeight": "700",
                                            "color": "#2F6B57",
                                        },
                                    ),
                                ],
                                style={
                                    "flex": "1",
                                    "minWidth": "0",
                                    "padding": "20px 18px 15px 18px",
                                    "backgroundColor": "#F1F7F3",
                                    "border": "1px solid #9CC9B4",
                                    "borderRadius": "14px",
                                    "boxSizing": "border-box",
                                },
                            ),

                            # ---------------- TIEMPO ----------------
                            html.Div(
                                [
                                    html.Div(
                                        [
                                            html.Div(
                                                [
                                                    html.Div(
                                                        "Tiempo (s)",
                                                        style={
                                                            "fontSize": "18px",
                                                            "fontWeight": "700",
                                                            "color": "#1E3A31",
                                                        },
                                                    ),
                                                    html.Div(
                                                        "Rango típico en radiografía: 0.01 – 2 s",
                                                        style={
                                                            "fontSize": "12px",
                                                            "color": "#2F6B57",
                                                            "marginTop": "5px",
                                                        },
                                                    ),
                                                ],
                                                style={
                                                    "flex": "1",
                                                },
                                            ),

                                            html.Div(
                                                [
                                                    html.Span(
                                                        "0.1",
                                                        id="teoria-tiempo-output",
                                                        style={
                                                            "display": "flex",
                                                            "alignItems": "center",
                                                            "justifyContent": "center",
                                                            "minWidth": "78px",
                                                            "height": "58px",
                                                            "padding": "0 10px",
                                                            "boxSizing": "border-box",
                                                            "backgroundColor": "#1E3A31",
                                                            "color": "#FFFFFF",
                                                            "border": "1px solid #2F6B57",
                                                            "borderRadius": "9px",
                                                            "fontSize": "22px",
                                                            "fontWeight": "800",
                                                        },
                                                    ),
                                                ],
                                                style={
                                                    "marginLeft": "15px",
                                                },
                                            ),
                                        ],
                                        style={
                                            "display": "flex",
                                            "alignItems": "center",
                                            "marginBottom": "13px",
                                        },
                                    ),

                                    dcc.Slider(
                                        id="teoria-tiempo-slider",
                                        min=0.01,
                                        max=2,
                                        step=0.01,
                                        value=0.1,
                                        marks={
                                            0.01: {
                                                "label": "0.01",
                                                "style": {
                                                    "color": "#1E3A31",
                                                    "fontWeight": "600",
                                                },
                                            },
                                            0.5: {
                                                "label": "0.5",
                                                "style": {
                                                    "color": "#1E3A31",
                                                    "fontWeight": "600",
                                                },
                                            },
                                            1: {
                                                "label": "1",
                                                "style": {
                                                    "color": "#1E3A31",
                                                    "fontWeight": "600",
                                                },
                                            },
                                            2: {
                                                "label": "2",
                                                "style": {
                                                    "color": "#1E3A31",
                                                    "fontWeight": "600",
                                                },
                                            },
                                        },
                                    ),

                                    html.Div(
                                        "s",
                                        style={
                                            "marginTop": "10px",
                                            "textAlign": "right",
                                            "fontSize": "12px",
                                            "fontWeight": "700",
                                            "color": "#2F6B57",
                                        },
                                    ),
                                ],
                                style={
                                    "flex": "1",
                                    "minWidth": "0",
                                    "padding": "20px 18px 15px 18px",
                                    "backgroundColor": "#F1F7F3",
                                    "border": "1px solid #9CC9B4",
                                    "borderRadius": "14px",
                                    "boxSizing": "border-box",
                                },
                            ),

                        ],
                        style={
                            "display": "flex",
                            "gap": "20px",
                            "width": "100%",
                            "marginBottom": "22px",
                        },
                    ),

                    # ---------------- RESULTADO ----------------
                    html.Div(
                        [
                            html.Span(
                                "mAs = ",
                                style={
                                    "fontSize": "25px",
                                    "fontWeight": "700",
                                    "color": "#9CC9B4",
                                },
                            ),

                            html.Span(
                                "10.00",
                                id="teoria-mas-output",
                                style={
                                    "fontSize": "32px",
                                    "fontWeight": "900",
                                    "color": "#FFFFFF",
                                },
                            ),
                        ],
                        style={
                            "width": "100%",
                            "minHeight": "94px",
                            "display": "flex",
                            "alignItems": "center",
                            "justifyContent": "center",
                            "boxSizing": "border-box",
                            "backgroundColor": "#1E3A31",
                            "border": "1px solid #2F6B57",
                            "borderRadius": "14px",
                        },
                    ),

                ],
                className="teoria-interactive",
                style={
                    "width": "100%",
                    "maxWidth": "100%",
                    "padding": "28px 28px 26px 28px",
                    "boxSizing": "border-box",
                    "backgroundColor": "rgb(255, 251, 247)",
                    "border": "1px solid #9CC9B4",
                    "borderRadius": "18px",
                    "color": "#1E3A31",
                    "marginTop": "28px",
                },
            ),

        ],
        className="teoria-section",
    )


# ============================================================
# SECCIÓN 5 — FILTRACIÓN
# ============================================================

def seccion_filtracion():

    return html.Div(
        [

            html.H2(
                [html.I(className="fa-solid fa-shield-halved", style={"marginRight": "8px"}), "Filtración"],
                className="teoria-section-title"
            ),

            html.P(
                "La filtración es el proceso de absorber fotones de Rayos X "
                "de baja energía antes de que entren al paciente. Estos "
                "fotones serían absorbidos casi por completo y contribuirían "
                "a la dosis sin aportar información útil a la imagen.",
                className="teoria-intro",
            ),

            _flujo(
                [
                    "HAZ PRODUCIDO",
                    "FILTRACIÓN",
                    "ELIMINACIÓN DE FOTONES DE BAJA ENERGÍA",
                    "HAZ ÚTIL",
                ]
            ),

            html.Div(
                [

                    _tarjeta(
                        "¿Qué elimina?",
                        [
                            html.P(
                                "La filtración elimina principalmente "
                                "fotones de baja energía."
                            ),

                            html.P(
                                "Estos fotones tienen poca capacidad de "
                                "penetración y pueden aumentar la dosis "
                                "sin contribuir significativamente a la imagen."
                            ),
                        ],
                        html.I(className="fa-solid fa-shield-halved"),
                    ),

                    _tarjeta(
                        "Material filtrante",
                        [
                            html.P(
                                "El material utilizado para la filtración "
                                "absorbe preferentemente los fotones "
                                "de menor energía."
                            ),

                            html.P(
                                "El resultado es un haz más penetrante. Por norma, la filtración total mínima es de ≈2,5 mm de Al equivalente (sobre 70 kVp): inherente (ampolla, aceite) + añadida."
                            ),
                        ],
                        html.I(className="fa-solid fa-cubes"),
                    ),

                    _tarjeta(
                        "Endurecimiento del haz",
                        [
                            html.P(
                                "Al eliminar los fotones de baja energía, "
                                "aumenta la energía media del haz."
                            ),

                            html.P(
                                (
                                    "Este fenómeno se denomina endurecimiento del haz y se cuantifica con la capa "
                                    "hemirreductora (CHR = ln 2 / μ)."
                                )
                            ),
                        ],
                        html.I(className="fa-solid fa-chart-line"),
                    ),

                ],
                className="teoria-grid",
            ),

            html.Div(
                [
                    html.Div(
                        [
                            html.H3(
                                "¿Qué está mostrando el esquema?",
                                style={
                                    "margin": "0 0 9px 0",
                                    "fontSize": "20px",
                                    "color": "#1E3A31",
                                },
                            ),
                            html.P(
                                "El filtro se coloca en la trayectoria del haz "
                                "para absorber preferentemente los fotones de "
                                "menor energía. Después de atravesar el material "
                                "filtrante, el haz contiene una proporción mayor "
                                "de fotones de energía más alta.",
                                style={
                                    "margin": "0",
                                    "fontSize": "13px",
                                    "lineHeight": "1.65",
                                    "color": "#2F6B57",
                                },
                            ),
                        ],
                        style={
                            "padding": "15px 17px",
                            "marginBottom": "12px",
                            "backgroundColor": "rgb(255, 251, 247)",
                            "border": "1px solid #9CC9B4",
                            "borderRadius": "12px",
                        },
                    ),
                    _imagen(
                        "filtracion.png",
                        "Esquema de filtración de Rayos X"
                    ),
                    html.Div(
                        [
                            html.Span(
                                "HAZ INICIAL",
                                style={
                                    "fontWeight": "800",
                                    "color": "#1E3A31",
                                    "fontSize": "11px",
                                },
                            ),
                            html.Span(
                                "  →  ",
                                style={
                                    "color": "#2F6B57",
                                    "fontWeight": "800",
                                },
                            ),
                            html.Span(
                                "FILTRO",
                                style={
                                    "fontWeight": "800",
                                    "color": "#1E3A31",
                                    "fontSize": "11px",
                                },
                            ),
                            html.Span(
                                "  →  ",
                                style={
                                    "color": "#2F6B57",
                                    "fontWeight": "800",
                                },
                            ),
                            html.Span(
                                "HAZ MÁS PENETRANTE",
                                style={
                                    "fontWeight": "800",
                                    "color": "#1E3A31",
                                    "fontSize": "11px",
                                },
                            ),
                        ],
                        style={
                            "marginTop": "12px",
                            "padding": "12px",
                            "backgroundColor": "rgb(255, 251, 247)",
                            "border": "1px solid #9CC9B4",
                            "borderRadius": "11px",
                            "textAlign": "center",
                            "lineHeight": "1.6",
                        },
                    ),
                ],
                className="teoria-image-single",
            ),

        ],
        className="teoria-section",
    )


# ============================================================
# SECCIÓN 6 — COLIMACIÓN
# ============================================================

def seccion_colimacion():

    return html.Div(
        [

            html.H2(
                [html.I(className="fa-solid fa-bullseye", style={"marginRight": "8px"}), "Colimación"],
                className="teoria-section-title"
            ),

            html.P(
                "Los tubos de Rayos X generan radiación en muchas direcciones. "
                "La restricción del haz limita el campo que será irradiado, "
                "evitando exponer partes del paciente que no necesitan ser "
                "fotografiadas y ayudando a reducir los efectos de la "
                "dispersión Compton.",
                className="teoria-intro",
            ),

            _flujo(
                [
                    "HAZ AMPLIO",
                    "COLIMADOR",
                    "CAMPO LIMITADO",
                ]
            ),

            html.Div(
                [

                    _tarjeta(
                        "Diafragmas",
                        [
                            html.P(
                                "Son piezas planas de plomo con una abertura "
                                "centrada en el haz."
                            ),

                            html.P(
                                (
                                    "Son simples y económicos, pero el campo es fijo y suele quedar más grande que la zona de"
                                    " interés."
                                )                            ),
                        ],
                        "⬛",
                    ),

                    _tarjeta(
                        "Conos o cilindros",
                        [
                            html.P(
                                "Son tubos metálicos (conos o cilindros) de geometría fija; se usan en radiología dental y en algunas proyecciones de cráneo."
                            ),

                            html.P(
                                "Pueden presentar un desempeño algo mejor "
                                "que los diafragmas."
                            ),
                        ],
                        html.I(className="fa-solid fa-filter"),
                    ),

                    _tarjeta(
                        "Colimadores",
                        [
                            html.P(
                                "Son más flexibles y se utilizan en casi todos "
                                "los sistemas de proyección de Rayos X."
                            ),

                            html.P(
                                "Poseen diafragmas variables formados por "
                                "piezas móviles de plomo."
                            ),
                        ],
                        html.I(className="fa-solid fa-bullseye"),
                    ),

                ],
                className="teoria-grid",
            ),

            html.Div(
                [
                    html.Div(
                        [
                            html.H3(
                                "¿Qué hace el colimador?",
                                style={
                                    "margin": "0 0 9px 0",
                                    "fontSize": "20px",
                                    "color": "#1E3A31",
                                },
                            ),
                            html.P(
                                "El colimador restringe el tamaño y la forma del "
                                "campo irradiado. En el esquema puedes observar cómo "
                                "el haz primario se limita antes de llegar al objeto, "
                                "mientras que la radiación dispersa puede aparecer "
                                "después de la interacción con el objeto.",
                                style={
                                    "margin": "0",
                                    "fontSize": "13px",
                                    "lineHeight": "1.65",
                                    "color": "#2F6B57",
                                },
                            ),
                        ],
                        style={
                            "padding": "15px 17px",
                            "marginBottom": "12px",
                            "backgroundColor": "rgb(255, 251, 247)",
                            "border": "1px solid #9CC9B4",
                            "borderRadius": "12px",
                        },
                    ),
                    _imagen(
                        "colimacion.png",
                        "Esquema de colimación del haz de Rayos X"
                    ),
                    html.Div(
                        [
                            html.Div(
                                "Cómo interpretarlo",
                                style={
                                    "fontWeight": "800",
                                    "color": "#1E3A31",
                                    "fontSize": "12px",
                                    "marginBottom": "5px",
                                },
                            ),
                            html.P(
                                "Fuente → colimador → haz primario limitado → objeto. "
                                "La restricción del campo ayuda a evitar irradiar "
                                "regiones que no forman parte del área de interés.",
                                style={
                                    "margin": "0",
                                    "fontSize": "12px",
                                    "lineHeight": "1.55",
                                    "color": "#2F6B57",
                                },
                            ),
                        ],
                        style={
                            "marginTop": "12px",
                            "padding": "12px 14px",
                            "backgroundColor": "rgb(255, 251, 247)",
                            "border": "1px solid #9CC9B4",
                            "borderRadius": "11px",
                        },
                    ),
                ],
                className="teoria-image-single",
            ),

            html.Div(
                [

                    html.H3(
                        "¿Por qué es importante?"
                    ),

                    html.P(
                        "La restricción del haz reduce la exposición de zonas "
                        "que no forman parte del campo de imagen y ayuda a "
                        "reducir los efectos perjudiciales de la dispersión."
                    ),

                ],
                className="teoria-highlight",
            ),

        ],
        className="teoria-section",
    )


# ============================================================
# FUNCIÓN PRINCIPAL
# ============================================================

def mostrar_teoria():
    """
    Construye la sección completa de Teoría y Física de Rayos X.
    """

    return html.Div(
        [

            html.Div(
                [
                    html.Div(
                        [
                            html.Div(
                                "FUNDAMENTOS · RADIOLOGÍA",
                                style={
                                    "fontSize": "11px",
                                    "fontWeight": "700",
                                    "letterSpacing": "2px",
                                    "color": "#2F6B57",
                                    "marginBottom": "14px",
                                },
                            ),

                            html.H1(
                                "Fundamentos de Rayos X",
                                className="teoria-hero-title",
                                style={
                                    "margin": "0",
                                    "fontSize": "42px",
                                    "lineHeight": "1.1",
                                    "fontWeight": "700",
                                    "color": "#1E3A31",
                                },
                            ),

                            html.P(
                                "Comprende la física detrás de los Rayos X, "
                                "su producción y los principios que permiten "
                                "transformar la radiación en una imagen médica.",
                                className="teoria-hero-subtitle",
                                style={
                                    "margin": "16px 0 0 0",
                                    "maxWidth": "680px",
                                    "fontSize": "15px",
                                    "lineHeight": "1.7",
                                    "color": "#2F6B57",
                                },
                            ),

                            html.Div(
                                style={
                                    "width": "70px",
                                    "height": "3px",
                                    "backgroundColor": "#2F6B57",
                                    "borderRadius": "3px",
                                    "marginTop": "24px",
                                }
                            ),
                        ],
                        style={
                            "position": "relative",
                            "zIndex": "2",
                        },
                    ),

                    html.Img(
                        src="/assets/teoria/huesitos1.svg", # <-- Cambia el nombre si le pusiste otro
                        alt="Icono de fondo Rayos X",
                        style={
                            "position": "absolute",
                            "right": "55px",
                            "top": "50%",
                            "transform": "translateY(-50%)",
                            "width": "150px",        # Tamaño aproximado al emoji anterior
                            "height": "auto",
                            #"opacity": "0.5",       # Lo mantiene como marca de agua sutil
                            #"filter": "grayscale(1)", # Lo pone en blanco y negro. Si quieres color, borra esta línea.
                            "pointerEvents": "none",  # Evita que la imagen bloquee clics si es necesario
                        },
                    ),
                ],
                className="teoria-hero",
                style={
                    "position": "relative",
                    "overflow": "hidden",
                    "background": (
                        "linear-gradient("
                        "0deg, "
                        "rgb(255, 251, 247) 40%, "
                        "rgb(156, 201, 180) 100%"
                        ")"
                    ),
                    "border": "1px solid #9CC9B4",
                    "borderRadius": "18px",
                    "padding": "42px 46px",
                    "marginBottom": "28px",
                    "minHeight": "220px",
                    "boxSizing": "border-box",
                    "display": "flex",
                    "alignItems": "center",
                    "boxShadow": "0 12px 30px rgba(0, 0, 0, 0.18)",
                },
            ),

                        dcc.Tabs(
                id="teoria-tabs",
                value="fundamentos",
                className="teoria-tabs",
                children=[
                    dcc.Tab(
                        label=html.Span([
                            html.I(className="fa-solid fa-radiation", style={"marginRight": "8px"}),
                            "Fundamentos"
                        ]),
                        value="fundamentos",
                        className="teoria-tab",
                        selected_className="teoria-tab-selected",
                        children=seccion_fundamentos(),
                    ),

                    dcc.Tab(
                        label=html.Span([
                            html.I(className="fa-solid fa-bolt", style={"marginRight": "8px"}),
                            "Producción"
                        ]),
                        value="produccion",
                        className="teoria-tab",
                        selected_className="teoria-tab-selected",
                        children=[seccion_produccion(), bloque_videos("produccion")],
                    ),

                    dcc.Tab(
                        label=html.Span([
                            html.I(className="fa-solid fa-microscope", style={"marginRight": "8px"}),
                            "Tubo"
                        ]),
                        value="tubo",
                        className="teoria-tab",
                        selected_className="teoria-tab-selected",
                        children=[seccion_tubo(), bloque_videos("tubo")],
                    ),

                    dcc.Tab(
                        label=html.Span([
                            html.I(className="fa-solid fa-sliders", style={"marginRight": "8px"}),
                            "Parámetros"
                        ]),
                        value="parametros",
                        className="teoria-tab",
                        selected_className="teoria-tab-selected",
                        children=seccion_parametros(),
                    ),

                    dcc.Tab(
                        label=html.Span([
                            html.I(className="fa-solid fa-filter", style={"marginRight": "8px"}),
                            "Filtración"
                        ]),
                        value="filtracion",
                        className="teoria-tab",
                        selected_className="teoria-tab-selected",
                        children=seccion_filtracion(),
                    ),

                    dcc.Tab(
                        label=html.Span([
                            html.I(className="fa-solid fa-crosshairs", style={"marginRight": "8px"}),
                            "Colimación"
                        ]),
                        value="colimacion",
                        className="teoria-tab",
                        selected_className="teoria-tab-selected",
                        children=seccion_colimacion(),
                    ),
                    dcc.Tab(
                        label=html.Span([
                            html.I(className="fa-solid fa-square-root-variable", style={"marginRight": "8px"}),
                            "Fórmulas clave"
                        ]),
                        value="formulas",
                        className="teoria-tab",
                        selected_className="teoria-tab-selected",
                        children=seccion_formulas_produccion(),
                    ),
                ],
            ),

        ],
        className="teoria-container",
    )


# ============================================================
# CALLBACKS DEL MÓDULO
# ============================================================

def registrar_callbacks(app):
    """
    Actualiza el valor de mAs a partir de corriente (mA)
    y tiempo de exposición (s).
    """

    @app.callback(
        Output(
            "teoria-mas-output",
            "children"
        ),

        Input(
            "teoria-ma-slider",
            "value"
        ),

        Input(
            "teoria-tiempo-slider",
            "value"
        ),
    )
    def actualizar_mas(mA, tiempo):

        if mA is None or tiempo is None:
            return "0.00"

        return f"{float(mA) * float(tiempo):.2f}"