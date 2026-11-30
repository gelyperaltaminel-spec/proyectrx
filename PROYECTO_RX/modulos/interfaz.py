# ============================================================
# PLATAFORMA EDUCATIVA INTERACTIVA DE RAYOS X
# INTERFAZ PRINCIPAL
# Integrante 1 - Arquitectura + Interfaz
# ============================================================

from dash import ALL, dcc, html, Input, Output, State, no_update
import base64

from modulos.teoria_rx import mostrar_teoria
from modulos.formacion_imagen import mostrar_formacion
from modulos.procesamiento import mostrar_procesamiento
from modulos.analisis import mostrar_analisis
from modulos.gemini_rx import (
    mostrar_gemini,
    generar_respuesta_rapida
)

from modulos.imagenes_rx import generar_imagen_rx
from modulos.videos_rx import generar_videos_rx
from modulos.recursos_ia import buscar_fotos, enlaces_aprendizaje, videos_markdown
from modulos.visuales_rx import generar_visual_rx
from modulos.actividades import mostrar_actividades
from modulos.laboratorio_fisica import mostrar_laboratorio
from modulos.teoria_procesamiento import mostrar_teoria_procesamiento
from modulos.paper_torchxrayvision import mostrar_paper

# ============================================================
# PALETA DE COLORES
# ============================================================

# ============================================================
# PALETA DE COLORES
# ============================================================

THEME = {
    "bg": "#F1F7F3",
    "bg_secondary": "#FFFFFF",
    "card": "#FFFFFF",
    "green": "#9CC9B4",
    "green_light": "#2F6B57",
    "pink": "#2F6B57",
    "pink_light": "#1E3A31",
    "mauve": "#9CC9B4",
    "text": "#1E3A31",
    "text_secondary": "#2F6B57",
    "sidebar_text": "#1E3A31",
    "sidebar_muted": "#2F6B57",
    "card_text": "#1E3A31",
    "card_text_secondary": "#2F6B57",
    "border": "#2F6B57",
}

# ============================================================
# DETECTOR DE TIPO DE CONSULTA IA
# ============================================================


def detectar_tipo_consulta(pregunta):

    texto = pregunta.lower().strip()

    # 1. Recursos visuales educativos
    palabras_visual = [
        "cuadro", "tabla", "comparación", "comparacion",
        "comparar", "mapa conceptual", "mapa mental",
        "diagrama", "esquema"
    ]

    if any(p in texto for p in palabras_visual):
        return "visual"

    # 2. Videos
    palabras_video = [
        "video", "vídeo", "youtube",
        "tutorial", "demostración", "demostracion"
    ]

    if any(p in texto for p in palabras_video):
        return "video"

    # 3. Enlaces / recursos para aprender
    palabras_links = [
        "link", "enlace", "recurso", "dónde aprender", "donde aprender",
        "dónde estudiar", "donde estudiar", "bibliografía", "bibliografia", "páginas web", "paginas web"
    ]

    if any(p in texto for p in palabras_links):
        return "links"

    # 4. Fotos REALES (Wikimedia Commons): «muéstrame», «fotos», «cómo se ve»
    palabras_foto = [
        "muéstrame", "muestrame", "muestra ", "enséñame", "enseñame", "ensename",
        "foto", "fotografía", "fotografia", "cómo se ve", "como se ve", "quiero ver",
        "imagen real", "imágenes reales", "imagenes reales"
    ]

    verbos_generar = [
        "genera", "generar", "genérame", "generame", "crea ", "crear", "dibujar", "dibuja",
        "ilustra", "ilustrar", "diseña", "diseñar"
    ]

    if any(p in texto for p in palabras_foto) and not any(v in texto for v in verbos_generar):
        return "foto"

    # 5. Imágenes generadas por IA: exigir una solicitud explícita de generación
    verbos_imagen = [
        "genera", "generar", "genérame", "generame",
        "crea", "crear", "dibujar", "dibuja",
        "ilustra", "ilustrar", "diseña", "diseñar",
    ]

    palabras_visual_imagen = [
        "imagen", "imágenes", "imagenes",
        "fotografía", "fotografia", "foto",
        "radiografía", "radiografia",
        "radiografías", "radiografias",
        "ilustración", "ilustracion",
        "dibujo", "render"
    ]

    solicita_generacion = any(
        verbo in texto for verbo in verbos_imagen
    )

    menciona_imagen = any(
        palabra in texto for palabra in palabras_visual_imagen
    )

    if solicita_generacion and menciona_imagen:
        return "imagen"

    # 4. Todo lo demás va al buscador local + Gemini
    return "gemini"
# ============================================================
# ESTILOS
# ============================================================

STYLE_CONTAINER = {
    "backgroundColor": THEME["bg"],
    "minHeight": "100vh",
    "fontFamily": "'Lora', Georgia, serif",
    "color": THEME["text"],
}


STYLE_SIDEBAR = {
    "position": "fixed",
    "left": "0",
    "top": "0",
    "bottom": "0",
    "width": "255px",
    "padding": "28px 18px",
    "backgroundColor": "rgb(255 249 243)",
    "borderRight": f"1px solid {THEME['green']}",
    "boxSizing": "border-box",
    "overflowY": "auto",
    "boxShadow": "4px 0 24px rgba(47, 107, 87, 0.10)",
}


STYLE_CONTENT = {
    "marginLeft": "255px",
    "padding": "38px 44px 60px 44px",
    "minHeight": "100vh",
    "boxSizing": "border-box",
    "maxWidth": "1400px",
}


# ============================================================
# LOGOTIPO
# ============================================================

def crear_logo():
    return html.Div(
        [
            html.Div(
                [
                    # REEMPLAZAMOS EL EMOJI POR LA IMAGEN SVG
                    html.Img(
                        src="/assets/interfaz/logo_rx.svg", # Ruta de tu SVG
                        alt="Logo Rayos X",
                        style={
                            "width": "38px",       # Ajusta el tamaño a tu gusto
                            "height": "38px",
                            "marginRight": "12px", # Espacio entre el logo y el texto
                            "objectFit": "contain"
                        }
                    ),
                    html.Span(
                        "RAYOS X",
                        style={
                            "fontSize": "25px",
                            "fontWeight": "700",
                            "letterSpacing": "1.5px",
                            "color": THEME["text"],
                        },
                    ),
                ],
                style={"display": "flex", "alignItems": "center"},
            ),
            html.Div(
                "LIBRO ELECTRÓNICO INTERACTIVO",
                style={
                    "fontSize": "9px",
                    "letterSpacing": "1.4px",
                    "color": THEME["pink"],
                    "marginTop": "8px",
                    "fontWeight": "700",
                    "lineHeight": "1.5",
                },
            ),
            html.Div(
                style={
                    "height": "1px",
                    "backgroundColor": THEME["green"],
                    "marginTop": "22px",
                    "marginBottom": "25px",
                }
            ),
        ]
    )

# ============================================================
# ELEMENTO DEL MENÚ
# ============================================================

def crear_item_menu(icono, texto, ruta):

    return dcc.Link(
        html.Div(
            [
                # CAMBIO: Ahora usamos html.I y le pasamos las clases de Font Awesome + tu clase menu-icono
                html.I(
                    className=f"{icono} menu-icono",
                ),

                html.Span(
                    texto,
                    className="menu-texto",
                ),
            ],
            className="menu-item",
        ),
        href=ruta,
        style={
            "textDecoration": "none",
            "color": "inherit",
            "display": "block",
        },
    )

def crear_menu():
    return html.Div(
        [
            html.Div(
                "CONTENIDO",
                style={
                    "fontSize": "9px",
                    "letterSpacing": "1.7px",
                    "color": THEME["pink"],
                    "marginBottom": "12px",
                    "paddingLeft": "13px",
                    "fontWeight": "700",
                },
            ),
            # REEMPLAZAMOS LOS SÍMBOLOS POR ÍCONOS DE FONT AWESOME
            crear_item_menu("fa-solid fa-house", "Inicio", "/"),
            html.Div("1 · TEORÍA", className="menu-seccion"),
            crear_item_menu("fa-solid fa-radiation", "Fundamentos de RX", "/fundamentos"),
            crear_item_menu("fa-solid fa-image", "Formación de imagen", "/formacion"),
            crear_item_menu("fa-solid fa-flask", "Laboratorio de física", "/laboratorio"),
            crear_item_menu("fa-solid fa-square-root-variable", "Teoría del procesamiento",
                            "/teoria-procesamiento"),
            html.Div("2 · APLICACIÓN", className="menu-seccion"),
            crear_item_menu("fa-solid fa-sliders", "Procesamiento", "/procesamiento"),
            crear_item_menu("fa-solid fa-chart-line", "Análisis", "/analisis"),
            html.Div("3 · IMPLEMENTACIÓN DE PAPER", className="menu-seccion"),
            crear_item_menu("fa-solid fa-lungs", "IA · TorchXRayVision", "/paper"),
            html.Div("4 · EVALUACIÓN FINAL", className="menu-seccion"),
            crear_item_menu("fa-solid fa-clipboard-check", "Actividades", "/actividades"),
        ],
        className="app-menu",
    )

def crear_sidebar():
    return html.Div(
        [
            crear_logo(),
            crear_menu(),
            html.Div(
                [
                    html.Div("ÁREA DE APRENDIZAJE", style={
                        "fontSize": "9px",
                        "letterSpacing": "1.3px",
                        "color": THEME["sidebar_muted"],
                        "marginBottom": "6px",
                    }),
                    html.Div("Radiología · Imagenología", style={
                        "fontSize": "12px",
                        "fontWeight": "700",
                        "color": THEME["pink"],
                    }),
                    html.Div("Plataforma interactiva de Rayos X", style={
                        "fontSize": "10px",
                        "color": THEME["sidebar_muted"],
                        "marginTop": "4px",
                        "lineHeight": "1.4",
                    }),
                ],
                style={
                    "marginTop": "28px",
                    "borderTop": f"1px solid {THEME['green']}",
                    "paddingTop": "18px",
                },
            ),
        ],
        className="app-sidebar",
        style=STYLE_SIDEBAR,
    )

def crear_etiqueta(texto):
    return html.Div(
        texto.upper(),
        style={
            "fontSize": "10px",
            "letterSpacing": "2px",
            "color": THEME["pink"],
            "fontWeight": "700",
            "marginBottom": "14px",
        },
    )

def crear_tarjeta(icono, titulo, descripcion, ruta):
    return html.Div(
        [
            html.Div(
                [
                    html.I(
                        className=icono,
                        style={
                            "fontSize": "22px",
                            "marginRight": "12px",
                            "color": THEME["pink"], # Mantiene tu paleta
                            "width": "24px", # Para que los iconos queden alineados
                            "textAlign": "center"
                        }
                    ),
                    html.Span(titulo, style={
                        "fontSize": "18px",
                        "fontWeight": "700",
                        "color": THEME["card_text"],
                    }),
                ],
                style={
                    "display": "flex",
                    "alignItems": "center",
                    "marginBottom": "18px",
                },
            ),

            html.P(
                descripcion,
                style={
                    "fontSize": "13px",
                    "lineHeight": "1.65",
                    "color": THEME["card_text_secondary"],
                    "margin": "0 0 20px 0",
                    "textAlign": "justify",
                },
            ),

            dcc.Link(
                "Explorar →",
                href=ruta,
                className="explorar-link",
            ),
        ],
        className="home-card",
        style={
            "backgroundColor": "rgb(255 251 247)",
            "border": f"3px solid {THEME['border']}",
            "borderRadius": "14px",
            "padding": "26px 28px",
            "minHeight": "190px",
            "boxSizing": "border-box",
            "boxShadow": "0 6px 18px rgba(47, 107, 87, 0.14)",
        },
    )

def crear_indicador(numero, titulo):
    return html.Div(
        [
            html.Div(numero, style={
                "fontSize": "25px",
                "fontWeight": "700",
                "color": THEME["text"],
            }),
            html.Div(titulo, style={
                "fontSize": "10px",
                "color": THEME["sidebar_muted"],
                "marginTop": "4px",
            }),
        ],
        className="stat-card",
        style={
            "backgroundColor": THEME["bg_secondary"],
            "border": f"1px solid {THEME['green']}",
            "borderRadius": "10px",
            "padding": "13px 18px",
            "minWidth": "110px",
            "boxShadow": "0 3px 10px rgba(47, 107, 87, 0.10)",
        },
    )

def crear_inicio():
    return html.Div(
        [
            # ============================================================
            # HERO PRINCIPAL
            # ============================================================

            crear_etiqueta("Radiología · Imagenología"),
            html.H1(
                [
                    "Plataforma Educativa de ",
                    html.Span("Rayos X", style={"color": THEME["pink"]}),
                ],
                style={
                    "fontSize": "44px",
                    "fontWeight": "700",
                    "lineHeight": "1.15",
                    "letterSpacing": "-1px",
                    "margin": "0 0 14px 0",
                    "color": THEME["text"],
                },
            ),
            html.P(
                "Explora la física detrás de los Rayos X, la formación de imágenes, "
                "el procesamiento digital, el análisis radiográfico y un asistente de "
                "IA especializado — todo en un solo recorrido interactivo.",
                style={
                    "fontSize": "15px",
                    "lineHeight": "1.7",
                    "maxWidth": "820px",
                    "color": THEME["text_secondary"],
                    "margin": "0 0 28px 0",
                    "textAlign": "justify",
                },
            ),
            html.Div(
                style={
                    "width": "65px",
                    "height": "3px",
                    "backgroundColor": THEME["pink"],
                    "marginBottom": "32px",
                }
            ),
            dcc.Link(
                html.Button(
                    "COMENZAR RECORRIDO  →",
                    style={
                        "backgroundColor": THEME["pink"],
                        "color": THEME["bg"],
                        "border": "none",
                        "borderRadius": "7px",
                        "padding": "12px 22px",
                        "fontSize": "11px",
                        "fontWeight": "700",
                        "letterSpacing": "0.8px",
                        "cursor": "pointer",
                        "marginBottom": "35px",
                    },
                ),
                href="/fundamentos",
                style={"textDecoration": "none"},
            ),

            # ============================================================
            # GRILLA DE MÓDULOS · ELEMENTO PRINCIPAL DE LA PORTADA
            # ============================================================

            html.Div(
                [
                    html.H2("Comienza tu recorrido", style={
                        "fontSize": "23px",
                        "fontWeight": "700",
                        "margin": "0 0 7px 0",
                        "color": THEME["text"],
                    }),
                    html.P("Explora la plataforma paso a paso.", style={
                        "fontSize": "12px",
                        "color": THEME["text_secondary"],
                        "margin": "0 0 22px 0",
                    }),
                    html.Div(
    [
        crear_tarjeta(
            "fa-solid fa-radiation",
            "Fundamentos de RX",
            "Comprende la naturaleza de los Rayos X, sus propiedades y los principios físicos que permiten su utilización.",
            "/fundamentos",
        ),
        crear_tarjeta(
            "fa-solid fa-bolt",
            "Producción de RX",
            "Conoce el funcionamiento del tubo de Rayos X, el cátodo, el ánodo y la producción de radiación.",
            "/produccion",
        ),
        crear_tarjeta(
            "fa-solid fa-image",
            "Formación de imagen",
            "Explora la atenuación, las interacciones con la materia y el proceso de formación de una imagen radiográfica.",
            "/formacion",
        ),
        crear_tarjeta(
            "fa-solid fa-flask",
            "Laboratorio de física",
            "Simuladores con fórmulas: Beer-Lambert, espectro del tubo, ley del inverso del cuadrado, ruido cuántico y contraste.",
            "/laboratorio",
        ),
        crear_tarjeta(
            "fa-solid fa-square-root-variable",
            "Teoría del procesamiento",
            "Las ecuaciones de cada método (brillo, gamma, GHE, CLAHE, Gaussiano, Mediana, Bilateral, Sobel) y de las métricas, con demos interactivas.",
            "/teoria-procesamiento",
        ),
        crear_tarjeta(
            "fa-solid fa-sliders",
            "Procesamiento",
            "Aplica los métodos sobre tus radiografías y comprende diferentes técnicas de procesamiento digital.",
            "/procesamiento",
        ),
        crear_tarjeta(
            "fa-solid fa-chart-line",
            "Análisis",
            "Obtén información cuantitativa de las imágenes y compara diferentes resultados.",
            "/analisis",
        ),
        crear_tarjeta(
            "fa-solid fa-lungs",
            "IA · TorchXRayVision (paper)",
            "Implementación interactiva de Cohen et al. (MIDL 2022): clasificación con varios modelos, Grad-CAM, segmentación, autoencoder y robustez.",
            "/paper",
        ),
    ],
    className="home-grid",
    style={
        "display": "grid",
        "gridTemplateColumns": "repeat(2, minmax(280px, 1fr))",
        "gap": "18px",
        "maxWidth": "1100px",
    },
),
                ]
            ),

            # ============================================================
            # UN POCO DE HISTORIA (CIERRE DE LA PORTADA)
            # ============================================================

            html.Div(
                [
                    html.Br(),
                    html.Div(
                        "UN POCO DE HISTORIA",
                        style={
                            "fontSize": "18px",
                            "letterSpacing": "2px",
                            "fontWeight": "700",
                            "color": THEME["pink"],
                            "marginBottom": "10px",
                        },
                    ),
                    html.H2(
                        "De Röntgen a Curie: los orígenes de los Rayos X",
                        style={
                            "fontSize": "23px",
                            "fontWeight": "700",
                            "margin": "0 0 7px 0",
                            "color": THEME["text"],
                        },
                    ),
                    html.P(
                        "Conoce a las personas y los hechos que dieron origen a la radiología.",
                        style={
                            "fontSize": "12px",
                            "color": THEME["text_secondary"],
                            "margin": "0 0 22px 0",
                        },
                    ),
                ]
            ),

            html.Div(
                [
                    # --------------------------------------------------------
                    # COLUMNA PRINCIPAL: INTRODUCCIÓN
                    # --------------------------------------------------------

                    html.Div(
                        [
                            html.Div(
                                "BIENVENIDO AL MUNDO DE LOS RAYOS X",
                                style={
                                    "fontSize": "10px",
                                    "letterSpacing": "2px",
                                    "fontWeight": "700",
                                    "color": THEME["pink"],
                                    "marginBottom": "12px",
                                },
                            ),

                            html.H2(
                                "Una ventana al interior del cuerpo humano",
                                style={
                                    "fontSize": "29px",
                                    "fontWeight": "700",
                                    "lineHeight": "1.25",
                                    "color": THEME["text"],
                                    "margin": "0 0 15px 0",
                                },
                            ),

                            html.P(
                                "Los Rayos X revolucionaron la medicina al permitir "
                                "observar el interior del cuerpo humano sin necesidad "
                                "de realizar una cirugía. En esta plataforma podrás "
                                "seguir el recorrido completo: desde la producción "
                                "de los Rayos X hasta la formación, procesamiento "
                                "y análisis de una imagen radiográfica.",
                                style={
                                    "fontSize": "14px",
                                    "lineHeight": "1.8",
                                    "color": THEME["card_text_secondary"],
                                    "maxWidth": "600px",
                                    "textAlign": "justify",
                                    "margin": "0 0 22px 0",
                                },
                            ),

                            # ------------------------------------------------
                            # LÍNEA HISTÓRICA
                            # ------------------------------------------------

                            html.Div(
                                [
                                    html.Div(
                                        "1895",
                                        style={
                                            "fontSize": "24px",
                                            "fontWeight": "700",
                                            "color": THEME["pink"],
                                            "minWidth": "65px",
                                        },
                                    ),

                                    html.Div(
                                        [
                                            html.Div(
                                                "Descubrimiento de los Rayos X",
                                                style={
                                                    "fontSize": "13px",
                                                    "fontWeight": "700",
                                                    "color": THEME["text"],
                                                    "marginBottom": "4px",
                                                },
                                            ),

                                            html.Div(
                                                "Wilhelm Conrad Röntgen identifica "
                                                "una nueva forma de radiación.",
                                                style={
                                                    "fontSize": "12px",
                                                    "lineHeight": "1.5",
                                                    "color": THEME[
                                                        "card_text_secondary"
                                                    ],
                                                },
                                            ),
                                        ],
                                        style={
                                            "borderLeft": (
                                                f"2px solid "
                                                f"{THEME['pink']}"
                                            ),
                                            "paddingLeft": "16px",
                                        },
                                    ),
                                ],
                                style={
                                    "display": "flex",
                                    "alignItems": "center",
                                    "gap": "12px",
                                    "marginBottom": "24px",
                                },
                            ),

                            # ------------------------------------------------
                            # DATOS CURIOSOS
                            # ------------------------------------------------

                            html.Div(
                                [
                                    html.Div(
                                        [
                                            html.Div(
                                                "01",
                                                style={
                                                    "fontSize": "10px",
                                                    "fontWeight": "700",
                                                    "color": THEME["pink"],
                                                    "marginBottom": "5px",
                                                },
                                            ),

                                            html.Div(
                                                "La primera radiografía médica "
                                                "fue realizada sobre una mano.",
                                                style={
                                                    "fontSize": "12px",
                                                    "lineHeight": "1.5",
                                                    "color": THEME[
                                                        "card_text_secondary"
                                                    ],
                                                },
                                            ),
                                        ],
                                        style={
                                            "flex": "1",
                                            "padding": "12px 14px",
                                            "border": (
                                                f"2px solid "
                                                f"{THEME['green']}"
                                            ),
                                            "borderRadius": "9px",
                                            "backgroundColor": "rgb(252 244 235)",
                                        },
                                    ),

                                    html.Div(
                                        [
                                            html.Div(
                                                "02",
                                                style={
                                                    "fontSize": "10px",
                                                    "fontWeight": "700",
                                                    "color": THEME["pink"],
                                                    "marginBottom": "5px",
                                                },
                                            ),

                                            html.Div(
                                                "Los Rayos X son radiación "
                                                "electromagnética ionizante.",
                                                style={
                                                    "fontSize": "12px",
                                                    "lineHeight": "1.5",
                                                    "color": THEME[
                                                        "card_text_secondary"
                                                    ],
                                                },
                                            ),
                                        ],
                                        style={
                                            "flex": "1",
                                            "padding": "12px 14px",
                                            "border": (
                                                f"2px solid "
                                                f"{THEME['green']}"
                                            ),
                                            "borderRadius": "9px",
                                            "backgroundColor": "rgb(252 244 235)",
                                        },
                                    ),

                                    html.Div(
                                        [
                                            html.Div(
                                                "03",
                                                style={
                                                    "fontSize": "10px",
                                                    "fontWeight": "700",
                                                    "color": THEME["pink"],
                                                    "marginBottom": "5px",
                                                },
                                            ),

                                            html.Div(
                                                "Una radiografía puede revelar "
                                                "estructuras que no son visibles "
                                                "a simple vista.",
                                                style={
                                                    "fontSize": "12px",
                                                    "lineHeight": "1.5",
                                                    "color": THEME[
                                                        "card_text_secondary"
                                                    ],
                                                },
                                            ),
                                        ],
                                        style={
                                            "flex": "1",
                                            "padding": "12px 14px",
                                            "border": (
                                                f"2px solid "
                                                f"{THEME['green']}"
                                            ),
                                            "borderRadius": "9px",
                                            "backgroundColor": "rgb(252 244 235)",
                                        },
                                    ),
                                ],
                                style={
                                    "display": "flex",
                                    "gap": "12px",
                                    "maxWidth": "610px",
                                    "flexWrap": "wrap",
                                },
                            ),
                        ],
                        style={
                            "flex": "1.35",
                            "minWidth": "350px",
                        },
                    ),

                    # --------------------------------------------------------
                    # COLUMNA VISUAL: ESPACIO PARA IMAGEN HISTÓRICA
                    # --------------------------------------------------------

                    html.Div(
                        [
                            html.Div(
                                "UN POCO DE HISTORIA",
                                style={
                                    "fontSize": "9px",
                                    "letterSpacing": "1.8px",
                                    "fontWeight": "700",
                                    "color": THEME["pink"],
                                    "marginBottom": "12px",
                                    "textAlign": "center",
                                },
                            ),

                            html.Div(
                                [
                                    html.Img(
                                        src="/assets/interfaz/primera_radiografia.jpg",
                                        alt="Primera radiografía médica histórica",
                                        style={
                                            "width": "100%",
                                            "maxWidth": "245px",
                                            "height": "230px",
                                            "objectFit": "contain",
                                            "backgroundColor": "#111",
                                            "borderRadius": "8px",
                                            "display": "block",
                                            "marginBottom": "12px",
                                        },
                                    ),

                                    html.Div(
                                        "La primera radiografía",
                                        style={
                                            "fontSize": "15px",
                                            "fontWeight": "700",
                                            "color": THEME["text"],
                                            "textAlign": "center",
                                        },
                                    ),

                                    html.Div(
                                        "La famosa radiografía de la mano "
                                        "realizada en los primeros días del "
                                        "descubrimiento de los Rayos X.",
                                        style={
                                            "fontSize": "11px",
                                            "lineHeight": "1.5",
                                            "color": THEME[
                                                "card_text_secondary"
                                            ],
                                            "textAlign": "center",
                                            "maxWidth": "245px",
                                            "marginTop": "7px",
                                        },
                                    ),
                                ],
                                style={
                                    "minHeight": "220px",
                                    "display": "flex",
                                    "flexDirection": "column",
                                    "alignItems": "center",
                                    "justifyContent": "center",
                                    "background": "linear-gradient(145deg, rgb(255, 255, 255) 0%, rgb(229 220 205) 100%)",
                                    "border": (
                                        f"3px dashed "
                                        f"{THEME['border']}"
                                    ),
                                    "borderRadius": "12px",
                                    "padding": "20px",
                                    "boxSizing": "border-box",
                                },
                            ),

                            html.Div(
                                "Una ventana al interior del cuerpo humano.",
                                style={
                                    "fontSize": "10px",
                                    "fontStyle": "italic",
                                    "color": THEME["card_text_secondary"],
                                    "textAlign": "center",
                                    "marginTop": "10px",
                                },
                            ),
                        ],
                        style={
                            "flex": "0.8",
                            "minWidth": "260px",
                            "maxWidth": "330px",
                        },
                    ),
                ],
                style={
                    "display": "flex",
                    "alignItems": "center",
                    "gap": "42px",
                    "backgroundColor": "rgb(255, 251, 247)",
                    "border": (
                        f"3px solid "
                        f"{THEME['border']}"
                    ),
                    "borderRadius": "16px",
                    "padding": "32px 34px",
                    "maxWidth": "1100px",
                    "boxSizing": "border-box",
                    "marginBottom": "42px",
                },
            ),

            # ============================================================
            # MARIE CURIE · HISTORIA DE LA CIENCIA
            # ============================================================

            html.Div(
                [
                    html.Div(
                        [
                            html.Div(
                                "PERSONAJES QUE TRANSFORMARON LA CIENCIA",
                                style={
                                    "fontSize": "9px",
                                    "letterSpacing": "1.8px",
                                    "fontWeight": "700",
                                    "color": THEME["pink"],
                                    "marginBottom": "8px",
                                },
                            ),

                            html.H3(
                                "Marie Curie",
                                style={
                                    "fontSize": "23px",
                                    "fontWeight": "700",
                                    "color": THEME["text"],
                                    "margin": "0 0 8px 0",
                                },
                            ),

                            html.P(
                                "Marie Curie fue una figura fundamental en el "
                                "estudio de la radiactividad y recibió el Premio "
                                "Nobel de Física en 1903. Su trabajo pertenece a "
                                "la historia de la radiación y ayuda a comprender "
                                "el contexto científico en el que se desarrolló "
                                "la radiología.",
                                style={
                                    "fontSize": "12px",
                                    "lineHeight": "1.7",
                                    "color": THEME["card_text_secondary"],
                                    "maxWidth": "620px",
                                    "textAlign": "justify",
                                    "margin": "0",
                                },
                            ),
                        ],
                        style={
                            "flex": "1",
                            "minWidth": "300px",
                        },
                    ),

                    html.Div(
                        [
                            html.Img(
                                src="/assets/interfaz/marie_curie.jpg",
                                alt="Marie Curie",
                                style={
                                    "width": "150px",
                                    "height": "150px",
                                    "objectFit": "cover",
                                    "borderRadius": "10px",
                                    "display": "block",
                                },
                            ),
                        ],
                        style={
                            "flexShrink": "0",
                            "padding": "5px",
                            "border": (
                                f"3px solid "
                                f"{THEME['border']}"
                            ),
                            "borderRadius": "12px",
                            "backgroundColor": THEME["bg_secondary"],
                        },
                    ),
                ],
                style={
                    "display": "flex",
                    "alignItems": "center",
                    "justifyContent": "space-between",
                    "gap": "28px",
                    "backgroundColor": "rgb(255, 251, 247)",
                    "border": (
                        f"3px solid "
                        f"{THEME['border']}"
                    ),
                    "borderRadius": "14px",
                    "padding": "22px 26px",
                    "maxWidth": "1100px",
                    "boxSizing": "border-box",
                    "marginBottom": "42px",
                },
            ),
        ]
    )


def crear_pagina_provisional(titulo, descripcion, responsable):

    return html.Div(
        [

            crear_etiqueta("Módulo educativo"),

            html.H1(
                titulo,
                style={
                    "fontSize": "38px",
                    "fontWeight": "500",
                    "color": THEME["text"],
                    "marginBottom": "15px",
                },
            ),

            html.P(
                descripcion,
                style={
                    "fontSize": "15px",
                    "lineHeight": "1.7",
                    "color": THEME["text_secondary"],
                    "maxWidth": "700px",
                    "marginBottom": "30px",
                    "textAlign": "justify",
                },
            ),

            html.Div(
                [
                    html.Div(
                        "MÓDULO EN PREPARACIÓN",
                        style={
                            "fontSize": "10px",
                            "letterSpacing": "1.5px",
                            "color": THEME["pink_light"],
                            "fontWeight": "700",
                            "marginBottom": "10px",
                        },
                    ),

                    html.Div(
                        responsable,
                        style={
                            "fontSize": "13px",
                            "color": THEME["text_secondary"],
                        },
                    ),
                ],
                style={
                    "backgroundColor": THEME["card"],
                    "border": f"1px solid {THEME['border']}",
                    "borderLeft": f"3px solid {THEME['pink']}",
                    "borderRadius": "10px",
                    "padding": "22px",
                    "maxWidth": "700px",
                },
            ),

        ]
    )



# ============================================================
# ASISTENTE IA FLOTANTE
# ============================================================

def crear_asistente_flotante():
    return html.Div(
        [
            # Botón flotante
            html.Button(
                [
                    html.Span(html.I(className="fa-solid fa-wand-magic-sparkles"), style={
                        "fontSize": "18px",
                        "marginRight": "8px",
                    }),
                    "ASISTENTE IA",
                ],
                id="boton-asistente-ia",
                n_clicks=0,
                style={
                    "position": "fixed",
                    "right": "24px",
                    "bottom": "22px",
                    "zIndex": "1001",
                    "backgroundColor": THEME["pink"],
                    "color": THEME["bg_secondary"],
                    "border": f"1px solid {THEME['pink']}",
                    "borderRadius": "24px",
                    "padding": "13px 20px",
                    "fontSize": "11px",
                    "fontWeight": "700",
                    "letterSpacing": "1px",
                    "cursor": "pointer",
                    "boxShadow": "0 8px 24px rgba(0,0,0,0.28)",
                },
            ),

            # Ventana de conversación
            html.Div(
                [
                    html.Div(
                        [
                            html.Div(
                                [
                                    html.Div(html.I(className="fa-solid fa-wand-magic-sparkles"), style={
                                        "fontSize": "20px",
                                        "color": THEME["pink"],
                                        "marginRight": "10px",
                                    }),
                                    html.Div(
                                        [
                                            html.Div("ASISTENTE IA", style={
                                                "fontSize": "12px",
                                                "fontWeight": "700",
                                                "letterSpacing": "1px",
                                                "color": THEME["text"],
                                            }),
                                            html.Div("Rayos X · Tutor académico", style={
                                                "fontSize": "9px",
                                                "color": THEME["text_secondary"],
                                                "marginTop": "3px",
                                            }),
                                        ]
                                    ),
                                ],
                                style={"display": "flex", "alignItems": "center"},
                            ),
                            html.Button(
                                html.I(className="fa-solid fa-xmark"),
                                id="cerrar-asistente-ia",
                                n_clicks=0,
                                title="Cerrar asistente",
                                className="chat-cerrar",
                            ),
                        ],
                        style={
                            "display": "flex",
                            "justifyContent": "space-between",
                            "alignItems": "center",
                            "padding": "15px 16px",
                            "borderBottom": f"1px solid {THEME['green']}",
                        },
                    ),

                    html.Div(
                        id="historial-visible-gemini-flotante",
                        children=html.Div(
                            [
                                html.Div(
                                    "Hola, soy tu tutor de Rayos X. Busco la respuesta en los libros "
                                    "del curso (Bushong y Fauber) y te la explico en español. "
                                    "También puedo generar imágenes, diagramas o buscar videos.",
                                    style={"marginBottom": "10px"},
                                ),
                                html.Div("Prueba con:", style={"fontWeight": "700", "marginBottom": "6px"}),
                                html.Div(
                                    [
                                        html.Button(t, id={"tipo": "sugerencia-ia", "i": i}, n_clicks=0,
                                                    className="chat-sugerencia")
                                        for i, t in enumerate([
                                            "¿Qué es la capa hemirreductora?",
                                            "Muéstrame fotos de un tubo de rayos X",
                                            "Haz un diagrama de la producción de rayos X",
                                            "Tabla comparando efecto Compton y fotoeléctrico",
                                            "Videos sobre el filtro CLAHE",
                                            "Links para estudiar radiografía digital",
                                        ])
                                    ],
                                    style={"display": "flex", "flexWrap": "wrap", "gap": "6px"},
                                ),
                            ],
                            style={
                                "backgroundColor": THEME["bg"],
                                "color": THEME["text"],
                                "borderRadius": "10px",
                                "padding": "11px 12px",
                                "fontSize": "12px",
                                "lineHeight": "1.5",
                            },
                        ),
                        style={
                            "flex": "1",
                            "overflowY": "auto",
                            "padding": "14px",
                            "display": "flex",
                            "flexDirection": "column",
                            "gap": "9px",
                        },
                    ),

                    html.Div(
                        [html.Span(className="chat-punto"), html.Span(className="chat-punto"),
                         html.Span(className="chat-punto"),
                         html.Span("Buscando en los libros y redactando la respuesta…",
                                   style={"marginLeft": "8px"})],
                        id="asistente-pensando",
                        className="chat-pensando",
                        style={"display": "none"},
                    ),
                    html.Div(
                        [
                            dcc.Textarea(
                                id="input-pregunta-gemini-flotante",
                                placeholder="Escribe tu pregunta y presiona Enter…",
                                style={
                                    "width": "100%",
                                    "height": "58px",
                                    "resize": "none",
                                    "boxSizing": "border-box",
                                    "backgroundColor": THEME["bg"],
                                    "color": THEME["text"],
                                    "border": f"1px solid {THEME['green']}",
                                    "borderRadius": "9px",
                                    "padding": "9px 10px",
                                    "fontSize": "12px",
                                    "fontFamily": "'Lora', Georgia, serif",
                                    "outline": "none",
                                },
                            ),
                            html.Button(
                                "Preguntar →",
                                id="btn-consultar-gemini-flotante",
                                n_clicks=0,
                                style={
                                    "width": "100%",
                                    "marginTop": "8px",
                                    "backgroundColor": THEME["pink"],
                                    "color": THEME["bg_secondary"],
                                    "border": "none",
                                    "borderRadius": "8px",
                                    "padding": "10px",
                                    "fontSize": "10px",
                                    "fontWeight": "700",
                                    "letterSpacing": "0.8px",
                                    "cursor": "pointer",
                                },
                            ),
                        ],
                        style={
                            "padding": "12px 14px 14px 14px",
                            "borderTop": f"1px solid {THEME['green']}",
                        },
                    ),

                    dcc.Store(id="historial-gemini-flotante", data=[]),
                ],
                id="ventana-asistente-ia",
                style={
                    "display": "none",
                    "position": "fixed",
                    "right": "24px",
                    "bottom": "76px",
                    "width": "360px",
                    "height": "470px",
                    "zIndex": "1000",
                    "backgroundColor": THEME["bg_secondary"],
                    "border": f"1px solid {THEME['border']}",
                    "borderRadius": "15px",
                    "boxShadow": "0 18px 50px rgba(0,0,0,0.38)",
                    "overflow": "hidden",
                    "flexDirection": "column",
                },
            ),
        ]
    )


# ============================================================
# LAYOUT PRINCIPAL
# ============================================================

def crear_layout():

    return html.Div(
        [

            dcc.Location(
                id="url",
                refresh=False,
            ),

            dcc.Store(
                id="rx-contexto-gemini",
                data=None,
            ),

            dcc.Store(
                id="rx-histograma-contexto",
                data=None,
            ),

            # Pareja original/procesada compartida: Procesamiento → Análisis
            dcc.Store(
                id="rx-par-imagenes",
                storage_type="session",
                data=None,
            ),
            crear_sidebar(),

            html.Main(
                id="contenido-principal",
                children=crear_inicio(),
                className="app-main",
                style=STYLE_CONTENT,
            ),

            html.Div(
                id="asistente-flotante-contenedor",
                children=crear_asistente_flotante(),
            ),

        ],
        style=STYLE_CONTAINER,
    )
# ============================================================
# NAVEGACIÓN ENTRE SECCIONES
# ============================================================


# ============================================================
# RENDERIZAR RESPUESTAS DEL ASISTENTE (TEXTO + IMÁGENES)
# ============================================================

def renderizar_respuesta(respuesta):

    if isinstance(respuesta, dict):

        if respuesta.get("tipo") == "imagen":
            return html.Img(
                src=respuesta.get("contenido"),
                alt="Imagen generada por IA",
                style={
                    "width": "100%",
                    "maxWidth": "700px",
                    "height": "auto",
                    "borderRadius": "10px",
                    "marginTop": "10px",
                    "display": "block"
                }
            )

        if respuesta.get("tipo") == "galeria":
            return html.Div([
                html.Div([
                    html.A([html.Img(src=f["src"], alt=f["titulo"]), html.Div(f["titulo"], className="chat-foto-titulo")],
                           href=f["pagina"] or f["src"], target="_blank", className="chat-foto")
                    for f in respuesta.get("fotos", [])
                ], className="chat-galeria"),
                dcc.Markdown(respuesta.get("texto", ""), className="chat-markdown", link_target="_blank"),
            ])

        if respuesta.get("tipo") == "texto":
            return dcc.Markdown(
                respuesta.get("contenido", ""),
                className="chat-markdown",
                link_target="_blank",
                mathjax=True,
            )

        # Compatibilidad por si el generador devuelve directamente
        # {"ok": True, "imagen": ..., "mime_type": ...}.
        if respuesta.get("ok") is True and respuesta.get("imagen"):
            mime_type = respuesta.get("mime_type") or "image/png"
            imagen = respuesta["imagen"]

            if not imagen.startswith("data:"):
                imagen = f"data:{mime_type};base64,{imagen}"

            return html.Img(
                src=imagen,
                alt="Imagen generada por IA",
                style={
                    "width": "100%",
                    "maxWidth": "700px",
                    "height": "auto",
                    "borderRadius": "10px",
                    "marginTop": "10px",
                    "display": "block"
                }
            )

        if respuesta.get("ok") is False:
            return respuesta.get("error", "No se pudo generar la imagen.")

    if isinstance(respuesta, str):
        return dcc.Markdown(respuesta, className="chat-markdown", link_target="_blank", mathjax=True)

    return respuesta



# ============================================================
# RECORRIDO GUIADO: primero teoría, luego aplicación
# ============================================================

RECORRIDO = [
    ("/fundamentos", "Fundamentos de RX", "fa-solid fa-radiation"),
    ("/formacion", "Formación de imagen", "fa-solid fa-image"),
    ("/laboratorio", "Laboratorio de física", "fa-solid fa-flask"),
    ("/teoria-procesamiento", "Teoría del procesamiento", "fa-solid fa-square-root-variable"),
    ("/procesamiento", "Procesamiento", "fa-solid fa-sliders"),
    ("/analisis", "Análisis", "fa-solid fa-chart-line"),
    ("/paper", "IA · TorchXRayVision", "fa-solid fa-lungs"),
    ("/actividades", "Actividades", "fa-solid fa-clipboard-check"),
]

AVISOS_TEORIA = {
    "/procesamiento": "¿Qué ecuación aplica cada método? Revísala antes en «Teoría del procesamiento».",
    "/analisis": "Las fórmulas de MSE, PSNR, SSIM y entropía están explicadas en «Teoría del procesamiento».",
}


def envolver_con_recorrido(pathname, contenido):
    rutas = [r for r, _, _ in RECORRIDO]
    if pathname not in rutas:
        return contenido
    i = rutas.index(pathname)
    partes = []
    if pathname in AVISOS_TEORIA:
        partes.append(dcc.Link(
            html.Div([html.I(className="fa-solid fa-square-root-variable"),
                      html.Span(AVISOS_TEORIA[pathname]), html.Span("Ver teoría →", className="recorrido-cta")],
                     className="recorrido-aviso"),
            href="/teoria-procesamiento", style={"textDecoration": "none"}))
    # barra de progreso del recorrido
    partes.append(html.Div([
        html.Div([html.Div(className="recorrido-punto" + (" hecho" if j < i else " actual" if j == i else ""),
                           title=n) for j, (_, n, _) in enumerate(RECORRIDO)], className="recorrido-puntos"),
        html.Span(f"Paso {i + 1} de {len(RECORRIDO)}", className="recorrido-texto"),
    ], className="recorrido-barra"))
    partes.append(contenido)
    nav = []
    if i > 0:
        r, n, ic = RECORRIDO[i - 1]
        nav.append(dcc.Link([html.Span("← Anterior", className="recorrido-dir"),
                             html.Span([html.I(className=ic), " ", n])], href=r, className="recorrido-btn"))
    else:
        nav.append(html.Span())
    if i < len(RECORRIDO) - 1:
        r, n, ic = RECORRIDO[i + 1]
        nav.append(dcc.Link([html.Span("Siguiente →", className="recorrido-dir"),
                             html.Span([html.I(className=ic), " ", n])], href=r,
                            className="recorrido-btn siguiente"))
    partes.append(html.Div(nav, className="recorrido-nav"))
    return html.Div(partes)


def registrar_callbacks(app):

    @app.callback(
        Output("asistente-flotante-contenedor", "style"),
        Input("url", "pathname"),
    )
    def controlar_asistente(pathname):

        if pathname == "/actividades":
            return {"display": "none"}

        return {"display": "block"}

    @app.callback(
        Output("ventana-asistente-ia", "style"),
        Input("boton-asistente-ia", "n_clicks"),
        Input("cerrar-asistente-ia", "n_clicks"),
        State("ventana-asistente-ia", "style"),
        prevent_initial_call=True,
    )
    def alternar_asistente(abrir, cerrar, estilo_actual):
        from dash import callback_context

        if not callback_context.triggered:
            return no_update

        disparador = callback_context.triggered[0]["prop_id"].split(".")[0]
        abierta = (estilo_actual or {}).get("display") == "flex"

        # El botón flotante abre y también cierra (alternar); la «×» siempre cierra.
        if disparador == "boton-asistente-ia" and not abierta:
            return {
                "display": "flex",
                "position": "fixed",
                "right": "24px",
                "bottom": "76px",
                "width": "min(440px, calc(100vw - 48px))",
                "height": "min(620px, calc(100vh - 110px))",
                "zIndex": "1000",
                "backgroundColor": THEME["bg_secondary"],
                "border": f"1px solid {THEME['border']}",
                "borderRadius": "15px",
                "boxShadow": "0 18px 50px rgba(0,0,0,0.38)",
                "overflow": "hidden",
                "flexDirection": "column",
                "animation": "xrv-aparecer .25s ease both",
            }

        return {"display": "none"}

    @app.callback(
        Output("input-pregunta-gemini-flotante", "value", allow_duplicate=True),
        Input({"tipo": "sugerencia-ia", "i": ALL}, "n_clicks"),
        State({"tipo": "sugerencia-ia", "i": ALL}, "children"),
        prevent_initial_call=True,
    )
    def usar_sugerencia(clicks, textos):
        from dash import callback_context
        if not any(clicks or []):
            return no_update
        i = callback_context.triggered_id["i"]
        return textos[i]

    @app.callback(
        Output("historial-visible-gemini-flotante", "children"),
        Output("historial-gemini-flotante", "data"),
        Output("input-pregunta-gemini-flotante", "value"),
        Input("btn-consultar-gemini-flotante", "n_clicks"),
        State("input-pregunta-gemini-flotante", "value"),
        State("historial-gemini-flotante", "data"),
        State("rx-contexto-gemini", "data"),
        running=[
            (Output("btn-consultar-gemini-flotante", "disabled"), True, False),
            (Output("btn-consultar-gemini-flotante", "children"),
             "⏳ Buscando en los libros y pensando…", "Preguntar →"),
            (Output("asistente-pensando", "style"),
             {"display": "flex"}, {"display": "none"}),
        ],
        prevent_initial_call=True,
    )
    def consultar_asistente_flotante(
        n_clicks,
        pregunta,
        historial,
        contexto_rx
    ):
        if not pregunta or not pregunta.strip():
            return no_update, no_update, no_update

        if historial is None:
            historial = []

        pregunta = pregunta.strip()
        tipo = detectar_tipo_consulta(pregunta)

        if tipo == "imagen":
            try:
                resultado_imagen = generar_imagen_rx(
                    pregunta,
                    historial
                )

                if isinstance(resultado_imagen, dict) and resultado_imagen.get("ok"):
                    imagen_base64 = resultado_imagen.get("imagen")
                    mime_type = resultado_imagen.get("mime_type") or "image/png"

                    if not imagen_base64:
                        respuesta = "La generación terminó, pero no se recibió el archivo de imagen."
                    else:
                        # Dash necesita una URL de datos para mostrar la imagen.
                        if imagen_base64.startswith("data:"):
                            src_imagen = imagen_base64
                        else:
                            src_imagen = f"data:{mime_type};base64,{imagen_base64}"

                        respuesta = {
                            "tipo": "imagen",
                            "contenido": src_imagen
                        }

                elif isinstance(resultado_imagen, dict):
                    respuesta = (
                        "No se pudo generar la imagen: "
                        + str(resultado_imagen.get("error", "Error desconocido"))
                    )
                else:
                    respuesta = str(resultado_imagen)

            except Exception as error:
                respuesta = f"Error al generar la imagen: {error}"

        elif tipo == "video":
            respuesta = {"tipo": "texto", "contenido": videos_markdown(pregunta)}

        elif tipo == "links":
            respuesta = {
                "tipo": "texto",
                "contenido": "Aquí tienes recursos confiables para estudiar este tema:"
                             + enlaces_aprendizaje(pregunta),
            }

        elif tipo == "foto":
            try:
                from modulos.gemini_rx import traducir_consulta
                terminos = traducir_consulta(pregunta)
            except Exception:
                terminos = ""
            fotos = buscar_fotos(pregunta, terminos)
            if fotos:
                respuesta = {"tipo": "galeria", "fotos": fotos,
                             "texto": "Imágenes reales de Wikimedia Commons (archivo libre). "
                                      "Haz clic en una para ver la fuente y su descripción."
                                      + enlaces_aprendizaje(pregunta)}
            else:
                respuesta = {"tipo": "texto",
                             "contenido": "No encontré fotos para ese tema. Prueba con otras palabras "
                                          "(por ejemplo «tubo de rayos X» o «detector de panel plano»), "
                                          "o pídeme que **genere** una ilustración."
                                          + enlaces_aprendizaje(pregunta)}

        elif tipo == "visual":

            resultado_visual = generar_visual_rx(
                pregunta,
                historial
            )

            if resultado_visual.get("ok"):

                respuesta = html.Img(
                    src=(
                        "data:image/png;base64,"
                        + resultado_visual["imagen"]
                    ),
                    style={
                        "width": "100%",
                        "maxWidth": "700px",
                        "borderRadius": "10px",
                        "marginTop": "10px"
                    }
                )

            else:

                respuesta = (
                    "Error generando visual: "
                    + resultado_visual.get(
                        "error",
                        "Error desconocido"
                    )
                )

        else:
            respuesta = generar_respuesta_rapida(
                pregunta
            )
            # Cada respuesta termina con enlaces para seguir aprendiendo
            if isinstance(respuesta, str) and not respuesta.startswith("**Aviso"):
                respuesta = respuesta + enlaces_aprendizaje(pregunta)

        # Guardar respuestas compatibles con dcc.Store.
        # Las imágenes se guardan como URL data:image/...;base64,...
        if isinstance(respuesta, dict) and respuesta.get("tipo") in ("imagen", "texto", "galeria"):
            respuesta_historial = respuesta

        elif isinstance(respuesta, html.Img):
            respuesta_historial = {
                "tipo": "imagen",
                "contenido": respuesta.src
            }

        else:
            respuesta_historial = {
                "tipo": "texto",
                "contenido": str(respuesta)
            }


        nuevo_historial = historial + [{
            "pregunta": pregunta,
            "respuesta": respuesta_historial,
        }]

        mensajes = []

        for mensaje in nuevo_historial:
            mensajes.append(
                html.Div(
                    [
                        html.Div("Tú", style={
                            "fontSize": "9px",
                            "fontWeight": "700",
                            "color": THEME["pink"],
                            "marginBottom": "4px",
                        }),
                        html.Div(mensaje["pregunta"], style={
                            "fontSize": "11px",
                            "lineHeight": "1.45",
                            "color": THEME["text"],
                            "marginBottom": "8px",
                        }),
                        html.Div("ASISTENTE IA", style={
                            "fontSize": "9px",
                            "fontWeight": "700",
                            "color": THEME["green_light"],
                            "marginBottom": "4px",
                        }),
                        html.Div(
                            renderizar_respuesta(
                                mensaje["respuesta"]
                            ),
                            style={
                                "fontSize": "11px",
                                "lineHeight": "1.5",
                                "color": THEME["text"],
                                "whiteSpace": "normal",
                            }
                        ),
                    ],
                    style={
                        "backgroundColor": THEME["bg"],
                        "borderRadius": "10px",
                        "padding": "10px 11px",
                        "borderLeft": f"3px solid {THEME['pink']}",
                    },
                )
            )

        return mensajes, nuevo_historial, ""

    @app.callback(
        Output("contenido-principal", "children"),
        Input("url", "pathname")
    )
    def cambiar_pagina(pathname):
        return envolver_con_recorrido(pathname, _pagina(pathname))

    def _pagina(pathname):

        if pathname == "/":
            return crear_inicio()

        elif pathname == "/fundamentos":
            return mostrar_teoria()

        elif pathname == "/produccion":
            return mostrar_teoria()

        elif pathname == "/formacion":
            return mostrar_formacion()

        elif pathname == "/detectores":
            return mostrar_formacion()

        elif pathname == "/procesamiento":
            return mostrar_procesamiento()

        elif pathname == "/analisis":
            return mostrar_analisis()

        elif pathname == "/gemini":
            return mostrar_gemini()

        elif pathname == "/actividades":
            return mostrar_actividades()

        elif pathname == "/laboratorio":
            return mostrar_laboratorio()

        elif pathname == "/teoria-procesamiento":
            return mostrar_teoria_procesamiento()

        elif pathname in ("/paper", "/ia", "/torchxrayvision"):
            return mostrar_paper()

        else:
            return crear_inicio()
