import os

# Matplotlib debe usar el backend "Agg" (solo genera imágenes, sin ventanas):
# con el backend Tk por defecto, dibujar desde los hilos del servidor hace
# que Python se cierre con "Tcl_AsyncDelete: async handler deleted by the wrong thread".
import matplotlib
matplotlib.use("Agg")

import dash

from modulos.interfaz import (
    crear_layout,
    registrar_callbacks
)

from modulos.teoria_rx import (
    registrar_callbacks as registrar_callbacks_teoria
)

from modulos.procesamiento import (
    registrar_callbacks as registrar_callbacks_procesamiento
)

from modulos.actividades import (
    registrar_callbacks as registrar_callbacks_actividades
)

from modulos.analisis import (
    registrar_callbacks as registrar_callbacks_analisis
)

from modulos.laboratorio_fisica import (
    registrar_callbacks as registrar_callbacks_laboratorio
)

from modulos.teoria_procesamiento import (
    registrar_callbacks as registrar_callbacks_teoria_procesamiento
)

# Implementación del paper TorchXRayVision (Cohen et al., MIDL 2022)
from modulos.paper_torchxrayvision import (
    registrar_callbacks as registrar_callbacks_paper
)

from modulos.gemini_rx import precargar_indice_en_segundo_plano


# Modo público (PUBLICO=1): para compartir la página por Internet.
# Las librerías JavaScript de Dash/Plotly se cargan desde su CDN y las
# respuestas se comprimen, así la página carga rápido aunque el enlace sea lento.
PUBLICO = os.getenv("PUBLICO", "0") == "1"

app = dash.Dash(
    __name__,
    external_stylesheets=[
        "https://cdnjs.cloudflare.com/ajax/libs/font-awesome/6.0.0/css/all.min.css"
    ],
    title="Plataforma Educativa de Rayos X",
    suppress_callback_exceptions=True,
    serve_locally=not PUBLICO,
    compress=PUBLICO,
)


app.layout = crear_layout()
server = app.server


registrar_callbacks(app)

registrar_callbacks_teoria(app)

registrar_callbacks_procesamiento(app)

registrar_callbacks_actividades(app)

registrar_callbacks_analisis(app)

registrar_callbacks_laboratorio(app)

registrar_callbacks_teoria_procesamiento(app)

registrar_callbacks_paper(app)


if __name__ == "__main__":
    # En modo debug Dash reinicia el proceso; solo el proceso "hijo"
    # (WERKZEUG_RUN_MAIN) precarga el índice para no hacerlo dos veces.
    debug = os.getenv("DASH_DEBUG", "1") == "1"
    if not debug or os.environ.get("WERKZEUG_RUN_MAIN") == "true":
        precargar_indice_en_segundo_plano()
        from modulos.xrv_motor import precargar_en_segundo_plano
        precargar_en_segundo_plano()
    app.run(
        host="0.0.0.0",
        port=int(os.getenv("PORT", "8050")),
        debug=debug,
    )
