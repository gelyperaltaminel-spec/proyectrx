"""
Videos educativos.

Cada video se coloca SOLO en la pestaña donde es relevante, llamando a
bloque_videos("clave", ...) desde esa pestaña. Todos fueron verificados
(existen y permiten insertarse) con el servicio oEmbed de YouTube.
"""

from dash import html

VIDEOS = {
    "produccion": ("fWxdUYzU0go", "Producción de Rayos X hecha fácil", "RadioLogica"),
    "tubo": ("a8BYmkHC740", "Tubo de rayos X: partes y funciones", "Equipamiento Hospitalario"),
    "fotoelectrico": ("fAfRyGTi7hg", "Efecto fotoeléctrico en 1 minuto", "Profe X-Ray"),
    "compton": ("V4MGrgWA218", "Efecto Compton en 1 minuto", "Profe X-Ray"),
    "digital": ("x2zpSYhW-Fk", "Radiografía digital: directa e indirecta", "Yan Pagan"),
    "ecualizacion": ("BC31_smmFEs", "Ecualización del histograma", "Said Pertuz"),
    "filtros": ("GztMpKtrOv8", "Filtrado espacial por convolución: Gaussiano y Sobel", "J. A. Cortés Osorio"),
    "ia_radiologia": ("s2UEWsU_mHg", "Introducción a la inteligencia artificial en radiología", "RadioLili"),
    "gradcam": ("_QiebC9WxOc", "Grad-CAM explicado (en inglés, con subtítulos)", "A Data Odyssey"),
}


def bloque_videos(*claves, titulo="Video para reforzar"):
    videos = [VIDEOS[c] for c in claves if c in VIDEOS]
    if not videos:
        return None
    tarjetas = [
        html.Div([
            html.Iframe(
                src=f"https://www.youtube-nocookie.com/embed/{vid}?rel=0",
                className="video-iframe",
                allow="accelerometer; encrypted-media; gyroscope; picture-in-picture; fullscreen",
            ),
            html.Div([
                html.Div(nombre, className="video-titulo"),
                html.Div(canal, className="video-canal"),
            ], className="video-info"),
        ], className="video-card")
        for vid, nombre, canal in videos
    ]
    return html.Div([
        html.Div([html.I(className="fa-brands fa-youtube"),
                  " " + (titulo if len(videos) == 1 else titulo.replace("Video", "Videos"))],
                 className="video-seccion-titulo"),
        html.Div(tarjetas, className="video-grid" + (" uno" if len(videos) == 1 else "")),
    ], className="video-seccion")
