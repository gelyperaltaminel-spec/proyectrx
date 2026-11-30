"""
Módulo: Implementación del paper TorchXRayVision (Cohen et al., MIDL 2022)
==========================================================================

Ruta en la plataforma: /paper

Versión educativa y sencilla, con solo lo esencial:

    1. ¿Qué es? ............ resumen del paper y cómo funciona la implementación
    2. Preprocesamiento .... cadena común del paper (§3.1) paso a paso
    3. Diagnóstico IA ...... clasificación con modelos intercambiables (§2.1–2.3)
    4. ¿Dónde mira? ........ mapa de atención Grad-CAM
    5. Segmentación ........ estructuras anatómicas + índice cardiotorácico

La lógica de IA está en modulos/xrv_motor.py. Las funciones auxiliares de
este archivo (_card, _formula, _kpi, …) también las usan el Laboratorio y la
Teoría del procesamiento.
"""

from __future__ import annotations

import hashlib
import time

import numpy as np
import plotly.graph_objects as go
from dash import Input, Output, State, ctx, dcc, html, no_update

from modulos import xrv_motor as motor
from modulos.videos_educativos import bloque_videos

# ============================================================
# PALETA (misma que el resto de la plataforma)
# ============================================================

OSCURO = "#1E3A31"
VERDE = "#2F6B57"
VERDE_CLARO = "#9CC9B4"
CREMA = "rgb(255, 251, 247)"
FONDO = "#F1F7F3"
ACENTO = "#E07A5F"
AMBAR = "#E9A23B"
AZUL = "#3D7EA6"

# ============================================================
# COMPONENTES REUTILIZABLES
# ============================================================


def _formula(md: str, centrado: bool = True):
    return dcc.Markdown(md, mathjax=True, className="xrv-formula" + (" centrado" if centrado else ""))


def _md(texto: str):
    return dcc.Markdown(texto, mathjax=True, className="xrv-md")


def _card(titulo, hijos, icono="fa-solid fa-circle-info", clase=""):
    return html.Div(
        [
            html.Div(
                [html.I(className=f"{icono} xrv-card-icono"), html.H3(titulo, className="xrv-card-titulo")],
                className="xrv-card-head",
            ),
            html.Div(hijos, className="xrv-card-body"),
        ],
        className=f"xrv-card {clase}",
    )


def _concepto(titulo, texto, icono="fa-solid fa-lightbulb"):
    """Bloque desplegable de 'concepto clave'."""
    return html.Details(
        [
            html.Summary([html.I(className=f"{icono}"), html.Span(titulo)]),
            html.Div(_md(texto) if isinstance(texto, str) else texto, className="xrv-detalle-body"),
        ],
        className="xrv-detalle",
    )


def _kpi(titulo, valor, sub="", color=VERDE, id_valor=None):
    return html.Div(
        [
            html.Div(titulo, className="xrv-kpi-titulo"),
            html.Div(valor, className="xrv-kpi-valor", style={"color": color}, id=id_valor or f"kpi-{titulo}"),
            html.Div(sub, className="xrv-kpi-sub"),
        ],
        className="xrv-kpi",
    )


def _grid(hijos, cols="repeat(auto-fit, minmax(280px, 1fr))", gap="16px"):
    return html.Div(hijos, style={"display": "grid", "gridTemplateColumns": cols, "gap": gap})


def _boton(texto, id_, icono="fa-solid fa-play", secundario=False):
    return html.Button(
        [html.I(className=icono, style={"marginRight": "8px"}), texto],
        id=id_, n_clicks=0, className="xrv-boton" + (" secundario" if secundario else ""),
    )


def _cargando(hijo):
    return dcc.Loading(hijo, type="dot", color=VERDE)


def _aviso(texto, tipo="info"):
    """Texto breve de apoyo (discreto, sin recuadros llamativos)."""
    return html.Div(texto, className=f"xrv-aviso {tipo}")


def _texto(texto):
    return html.P(texto, className="xrv-texto")


def _fig_base(fig, alto=380):
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(255,255,255,0.6)",
        font=dict(family="Inter, Segoe UI, sans-serif", color=OSCURO, size=12),
        margin=dict(l=10, r=10, t=40, b=10), height=alto,
        hoverlabel=dict(bgcolor="white", font_color=OSCURO),
    )
    fig.update_xaxes(gridcolor="#DCE9E1", zerolinecolor="#BFD6CA")
    fig.update_yaxes(gridcolor="#DCE9E1", zerolinecolor="#BFD6CA")
    return fig


def _colormap(mapa: np.ndarray) -> np.ndarray:
    import matplotlib
    cmap = matplotlib.colormaps["jet"]
    return (cmap(np.clip(mapa, 0, 1))[..., :3] * 255).astype(np.uint8)


def _superponer(img: np.ndarray, mapa: np.ndarray, alpha: float) -> np.ndarray:
    gris = motor.a_uint8(img)[..., None].repeat(3, axis=2).astype(np.float32)
    color = _colormap(mapa).astype(np.float32)
    peso = alpha * (mapa[..., None] ** 0.7)
    return np.clip(gris * (1 - peso) + color * peso, 0, 255).astype(np.uint8)


def _imagen_grande(titulo, src, sub=""):
    return html.Div([html.Div(titulo, className="xrv-etiqueta"),
                     html.Img(src=src, className="xrv-img grande"),
                     html.Div(sub, className="xrv-sub")], className="xrv-img-card")


# ============================================================
# ANÁLISIS AUTOMÁTICO EN LENGUAJE SENCILLO
# ============================================================

# Dónde se esperaría ver cada hallazgo (fila, columna) en una placa PA.
# Columna: "der" = lado derecho del PACIENTE (izquierda de la imagen).
ZONA_ESPERADA = {
    "Cardiomegaly": ({"media", "inferior"}, {"centro"}, "la silueta cardiaca"),
    "Enlarged Cardiomediastinum": ({"superior", "media"}, {"centro"}, "el mediastino"),
    "Effusion": ({"inferior"}, {"der", "izq"}, "las bases y ángulos costofrénicos"),
    "Pneumothorax": ({"superior", "media"}, {"der", "izq"}, "la periferia del pulmón"),
    "Edema": ({"media", "inferior"}, {"der", "izq", "centro"}, "ambos campos pulmonares"),
    "Consolidation": ({"media", "inferior"}, {"der", "izq"}, "el parénquima pulmonar"),
    "Pneumonia": ({"media", "inferior"}, {"der", "izq"}, "el parénquima pulmonar"),
    "Atelectasis": ({"media", "inferior"}, {"der", "izq"}, "las bases pulmonares"),
    "Lung Opacity": ({"superior", "media", "inferior"}, {"der", "izq"}, "los campos pulmonares"),
    "Emphysema": ({"superior", "media"}, {"der", "izq"}, "los campos pulmonares"),
    "Nodule": ({"superior", "media", "inferior"}, {"der", "izq"}, "el pulmón"),
    "Mass": ({"superior", "media", "inferior"}, {"der", "izq"}, "el pulmón"),
    "Hernia": ({"inferior"}, {"centro"}, "la zona retrocardiaca / diafragma"),
    "Fracture": ({"superior", "media", "inferior"}, {"der", "izq"}, "las costillas o clavículas"),
}


def analizar_gradcam(mapa: np.ndarray, pat: str, p: float) -> list[str]:
    h, w = mapa.shape
    caliente = mapa >= 0.5
    area = 100 * float(caliente.mean())
    ys, xs = np.nonzero(mapa >= np.percentile(mapa, 95))
    cy, cx = (ys.mean() / h, xs.mean() / w) if len(ys) else (0.5, 0.5)
    fila = "superior" if cy < 0.36 else "media" if cy < 0.66 else "inferior"
    col = "der" if cx < 0.38 else "izq" if cx > 0.62 else "centro"
    nombre_col = {"der": "del lado derecho del paciente (izquierda de la imagen)",
                  "izq": "del lado izquierdo del paciente (derecha de la imagen)",
                  "centro": "central (mediastino y corazón)"}[col]
    borde = float(((mapa >= 0.5)[:, : int(0.08 * w)].mean() + (mapa >= 0.5)[:, int(0.92 * w):].mean()
                   + (mapa >= 0.5)[: int(0.08 * h), :].mean()) / 3)

    textos = [
        f"**Resultado:** el modelo da **p = {p:.2f}** para *{motor.traducir(pat)}* "
        f"({'lo considera presente' if p >= 0.5 else 'lo considera poco probable'}).",
        f"**Dónde mira:** la zona más roja está en la región **{fila} {nombre_col}**.",
        f"**Extensión:** la atención es **{'focal' if area < 15 else 'moderada' if area < 35 else 'difusa'}** "
        f"(cubre ~{area:.0f} % de la imagen).",
    ]
    esperado = ZONA_ESPERADA.get(pat)
    if esperado:
        filas_ok, cols_ok, lugar = esperado
        if fila in filas_ok and col in cols_ok:
            textos.append(f"**¿Tiene sentido?** Sí: coincide con donde suele verse este hallazgo ({lugar}).")
        else:
            textos.append(f"**¿Tiene sentido?** No del todo: este hallazgo suele verse en {lugar}. El modelo "
                          "podría estar usando otras pistas de la imagen.")
    if borde > 0.15:
        textos.append("**Atención:** parte del mapa cae en los **bordes** de la placa (marcas, letras o "
                      "electrodos). Es un ejemplo de «atajo»: la IA puede fijarse en detalles que no son anatomía.")
    if p < 0.2:
        textos.append("Como la probabilidad es baja, el mapa muestra qué zonas **mira para descartar** el "
                      "hallazgo; no indica una lesión.")
    return textos


def analizar_segmentacion(r: dict, ict: dict | None) -> list[str]:
    m, est = r["mascaras"], r["estructuras"]
    area = {e: 100 * float(m[i].mean()) for i, e in enumerate(est)}
    detectadas = [TRAD_ESTRUCTURAS_SEG.get(e, e) for e, a in area.items() if a > 0.3]
    textos = [f"**Estructuras detectadas:** {len(detectadas)} de 14 "
              f"({', '.join(detectadas[:6])}{'…' if len(detectadas) > 6 else ''})."]
    pi, pd = area.get("Left Lung", 0), area.get("Right Lung", 0)
    if pi > 0.3 and pd > 0.3:
        dif = abs(pi - pd) / max(pi, pd)
        textos.append(f"**Pulmones:** derecho {pd:.1f} % y izquierdo {pi:.1f} % de la imagen. "
                      + ("Son de tamaño **similar** (lo normal: el derecho es algo mayor)." if dif < 0.2 else
                         "Hay una **asimetría marcada**: puede deberse a la posición, a una rotación o a un "
                         "hallazgo que ocupa un hemitórax."))
    if ict:
        v = ict["ict"]
        textos.append(f"**Corazón:** ocupa {area.get('Heart', 0):.1f} % de la imagen; su ancho es "
                      f"{ict['ancho_corazon']} px frente a {ict['ancho_torax']} px del tórax → **ICT = {v:.2f}**, "
                      + ("dentro de lo normal." if v <= 0.5 else "por encima de 0.50 (sugiere cardiomegalia en PA)."))
    else:
        textos.append("No se pudo medir el ICT: no se encontraron corazón y pulmones a la vez. "
                      "Suele pasar con placas laterales o de otras regiones.")
    return textos


TRAD_ESTRUCTURAS_SEG = motor.TRAD_ESTRUCTURAS


def _analisis(titulo, lineas):
    return html.Div([html.Div([html.I(className="fa-solid fa-magnifying-glass-chart"), " " + titulo],
                              className="xrv-analisis-titulo"),
                     html.Ul([html.Li(dcc.Markdown(t, className="xrv-md")) for t in lineas])],
                    className="xrv-analisis")


# ============================================================
# ESTADO: IMAGEN SELECCIONADA
# ============================================================

_cache_lecturas: dict = {}
_cache_resultados: dict = {}


def _clave_imagen(store) -> str | None:
    if not store:
        return None
    if store.get("tipo") == "ejemplo":
        return "ej:" + store["nombre"]
    return "up:" + hashlib.md5(store.get("contents", "").encode()).hexdigest()


class NoEsTorax(ValueError):
    pass


def _lectura(store) -> dict:
    clave = _clave_imagen(store)
    if clave is None:
        raise ValueError("Primero elige una radiografía de ejemplo o sube una imagen.")
    if store.get("valida") is False:
        raise NoEsTorax("La imagen cargada no es una radiografía de tórax. Los modelos de TorchXRayVision solo "
                        "funcionan con tórax frontales (PA o AP): sube otra imagen o elige un ejemplo.")
    if clave not in _cache_lecturas:
        if store["tipo"] == "ejemplo":
            _cache_lecturas[clave] = motor.leer_ejemplo(store["nombre"])
        else:
            _cache_lecturas[clave] = motor.leer_contents(store["contents"], store.get("filename"))
        if len(_cache_lecturas) > 12:
            _cache_lecturas.pop(next(iter(_cache_lecturas)))
    return _cache_lecturas[clave]


def _memo(clave, funcion):
    if clave not in _cache_resultados:
        _cache_resultados[clave] = funcion()
        if len(_cache_resultados) > 60:
            _cache_resultados.pop(next(iter(_cache_resultados)))
    return _cache_resultados[clave]


# ============================================================
# SELECTOR DE IMAGEN (compartido por todas las pestañas)
# ============================================================


def _selector_imagen():
    ejemplos = motor.listar_ejemplos()
    return html.Div(
        [
            html.Div(
                [
                    html.Div("Elige una radiografía", className="xrv-selector-titulo"),
                    dcc.Dropdown(id="xrv-ejemplo", options=ejemplos,
                                 value=ejemplos[0]["value"] if ejemplos else None,
                                 clearable=False, className="xrv-dropdown"),
                    html.Div("o sube una tuya", className="xrv-sub", style={"margin": "12px 0 4px"}),
                    dcc.Upload(
                        id="xrv-upload",
                        children=html.Div([html.I(className="fa-solid fa-cloud-arrow-up",
                                                  style={"fontSize": "26px"}),
                                           html.Div("Arrastra aquí o haz clic"),
                                           html.Div("PNG, JPG o DICOM", className="xrv-sub")]),
                        className="xrv-upload",
                        accept=".png,.jpg,.jpeg,.dcm,.dicom,image/png,image/jpeg,application/dicom",
                    ),
                    dcc.Loading(html.Div(id="xrv-info-imagen", className="xrv-info-imagen"),
                                type="dot", color=VERDE),
                ],
                className="xrv-selector-izq",
            ),
            html.Div(html.Img(id="xrv-miniatura", className="xrv-miniatura"), className="xrv-selector-der"),
            dcc.Store(id="xrv-img", storage_type="memory"),
        ],
        className="xrv-selector",
    )


# ============================================================
# PESTAÑA 1 · ¿QUÉ ES?
# ============================================================


def _paso(n, icono, titulo, texto):
    return html.Div([html.Div(str(n), className="guia-num"), html.I(className=icono + " guia-icono"),
                     html.B(titulo), html.Div(texto, className="xrv-sub")], className="guia-paso")


def tab_que_es():
    return html.Div([
        _grid([
            _card("El problema", _md(
                "La radiografía de tórax es el estudio de imagen **más común del mundo**. Hay muchos datasets y "
                "modelos de IA, pero cada grupo los prepara distinto y es difícil compararlos."),
                "fa-solid fa-circle-question"),
            _card("La propuesta del paper", _md(
                "**TorchXRayVision** (Cohen et al., 2022) es una librería que une **13 datasets públicos**, un "
                "**preprocesamiento común** y **modelos ya entrenados** que se pueden usar con una línea de código."),
                "fa-solid fa-puzzle-piece"),
            _card("Lo que hacemos aquí", _md(
                "Ejecutamos los **modelos reales** del paper sobre una radiografía: la preparamos, la "
                "clasificamos, vemos **dónde mira** la IA y **segmentamos** el corazón y los pulmones."),
                "fa-solid fa-laptop-medical"),
        ]),
        html.H3("¿Cómo funciona?", className="xrv-h3"),
        html.Div([
            _paso(1, "fa-solid fa-image", "Eliges la imagen", "Un ejemplo o una radiografía tuya."),
            _paso(2, "fa-solid fa-sliders", "Se prepara", "Escala [-1024, 1024], recorte y 224 × 224 px."),
            _paso(3, "fa-solid fa-brain", "La analiza la IA", "Red DenseNet-121 entrenada con miles de placas."),
            _paso(4, "fa-solid fa-chart-column", "Resultados", "Probabilidad de 18 hallazgos, mapa y segmentación."),
        ], className="guia-flujo"),
        _texto("Usa radiografías de tórax frontales (PA o AP). Al cargar una imagen, la plataforma la verifica "
               "con la segmentación anatómica: si no encuentra pulmones (por ejemplo, una mano o un abdomen) "
               "bloquea el análisis y te pide otra imagen. Esto es necesario porque el modelo por sí solo NO sabe "
               "reconocer que una imagen no es un tórax: igual entregaría 18 probabilidades sin sentido."),
        _texto("La primera vez que usas un modelo se descarga automáticamente (unos segundos); después es "
               "inmediato. Los resultados son educativos, no un diagnóstico."),
        html.Div([
            html.I(className="fa-solid fa-book"),
            html.Span(" Cohen, J. P. et al. (2022). TorchXRayVision: A library of chest X-ray datasets and models. "
                      "Proceedings of Machine Learning Research 172 (MIDL 2022). "),
            html.A("github.com/mlmed/torchxrayvision", href="https://github.com/mlmed/torchxrayvision",
                   target="_blank"),
        ], className="xrv-cita"),
        bloque_videos("ia_radiologia"),
    ])


# ============================================================
# PESTAÑA 2 · PREPROCESAMIENTO
# ============================================================


def tab_preproc():
    return html.Div([
        _texto("Antes de entrar al modelo, toda imagen pasa por los mismos 3 pasos (paper §3.1):"),
        _grid([
            _card("1 · Escalar", [
                _formula(r"$$x' = \left(\frac{2x}{x_{\max}} - 1\right)\cdot 1024$$"),
                _md("$x_{\\max}=2^{b}-1$ según los bits de la imagen (8 bits → 255). Se usa el rango "
                    "**posible**, no el mín/máx de la imagen, para no alterar su contraste."),
            ], "fa-solid fa-arrows-left-right-to-line"),
            _card("2 · Recorte central", [
                _formula(r"$$L=\min(H,W)$$"),
                _md("Se recorta un cuadrado de lado $L$ en el centro, sin deformar el tórax."),
            ], "fa-solid fa-crop-simple"),
            _card("3 · Redimensionar", [
                _formula(r"$$L\times L \;\rightarrow\; 224\times 224$$"),
                _md("Interpolación **bilineal** al tamaño con el que se entrenó el modelo."),
            ], "fa-solid fa-expand"),
        ]),
        _cargando(html.Div(id="xrv-pre-salida", style={"marginTop": "18px"})),
    ])


# ============================================================
# PESTAÑA 3 · DIAGNÓSTICO IA
# ============================================================

MODELOS_SIMPLES = ["densenet121-res224-all", "densenet121-res224-nih", "densenet121-res224-chex",
                   "densenet121-res224-pc"]


def tab_clasificacion():
    return html.Div([
        _grid([
            html.Div([
                html.Div("Modelo (¿con qué datos se entrenó?)", className="xrv-etiqueta"),
                dcc.RadioItems(id="xrv-modelos", className="xrv-checklist",
                              value="densenet121-res224-all",
                              options=[{"label": html.Span([html.B(motor.MODELOS[k]["nombre"]),
                                                            html.Span("  · " + motor.MODELOS[k]["datos"],
                                                                      className="xrv-sub")]),
                                        "value": k} for k in MODELOS_SIMPLES]),
                html.Div(_boton("Analizar radiografía", "xrv-btn-clasificar", "fa-solid fa-stethoscope"),
                         style={"marginTop": "14px"}),
            ], className="xrv-panel"),
            html.Div([
                html.Div("¿Cómo leer el resultado?", className="xrv-etiqueta"),
                _md("Cada hallazgo recibe una probabilidad independiente con la **sigmoide**:"),
                _formula(r"$$p=\frac{1}{1+e^{-z}}$$"),
                _md("Por eso **no suman 100 %**: una placa puede tener varios hallazgos a la vez. "
                    "Sobre **0.5** el modelo lo considera presente. «—» significa que ese dataset no tenía "
                    "esa etiqueta."),
            ], className="xrv-panel"),
        ], cols="minmax(300px, 1fr) minmax(300px, 1fr)"),
        dcc.Store(id="xrv-clas-store"),
        _cargando(html.Div(id="xrv-clas-salida", style={"marginTop": "18px"})),
        html.Div([
            _boton("Explicar resultados con IA (Gemini)", "xrv-btn-gemini", "fa-solid fa-wand-magic-sparkles",
                   secundario=True),
            _cargando(html.Div(id="xrv-gemini-salida", className="xrv-gemini")),
        ], style={"marginTop": "14px"}),
    ])


# ============================================================
# PESTAÑA 4 · ¿DÓNDE MIRA LA IA?
# ============================================================


def tab_saliencia():
    return html.Div([
        _grid([
            html.Div([
                _md("El mapa **Grad-CAM** colorea las zonas de la radiografía que más influyeron en la decisión "
                    "del modelo (rojo = más influencia):"),
                _formula(r"$$L^c=\mathrm{ReLU}\Big(\sum_k \alpha_k^c A^k\Big),\qquad "
                         r"\alpha_k^c=\frac{1}{Z}\sum_{i,j}\frac{\partial y^c}{\partial A^k_{ij}}$$"),
            ], className="xrv-panel"),
            html.Div([
                html.Div("Hallazgo", className="xrv-etiqueta"),
                dcc.Dropdown(id="xrv-sal-pat", value="__top__", clearable=False, className="xrv-dropdown",
                             options=[{"label": "El más probable", "value": "__top__"}] +
                                     [{"label": f"{motor.traducir(p)}", "value": p} for p in motor.TRADUCCIONES]),
                html.Div("Intensidad del color", className="xrv-etiqueta"),
                dcc.Slider(id="xrv-sal-alpha", min=0, max=1, step=0.05, value=0.6,
                           marks={0: "0", 0.5: "0.5", 1: "1"}),
                html.Div(_boton("Generar mapa", "xrv-btn-saliencia", "fa-solid fa-eye"), style={"marginTop": "10px"}),
            ], className="xrv-panel"),
        ], cols="minmax(0, 1.2fr) minmax(0, 1fr)"),
        _cargando(html.Div(id="xrv-sal-salida", style={"marginTop": "18px"})),
        bloque_videos("gradcam"),
    ])


# ============================================================
# PESTAÑA 5 · SEGMENTACIÓN
# ============================================================


def tab_segmentacion():
    return html.Div([
        _grid([
            html.Div([
                _md("Un modelo **PSPNet** incluido en la librería separa **14 estructuras anatómicas**. Con el "
                    "corazón y los pulmones calculamos el **índice cardiotorácico**:"),
                _formula(r"$$\text{ICT}=\frac{\text{ancho del corazón}}{\text{ancho del tórax}}$$"),
                _md("En PA, **ICT ≤ 0.50** es normal; mayor sugiere **cardiomegalia**."),
            ], className="xrv-panel"),
            html.Div([
                html.Div("Estructuras a mostrar", className="xrv-etiqueta"),
                dcc.Checklist(id="xrv-seg-estructuras", inline=True, className="xrv-checklist inline",
                              value=["Heart", "Left Lung", "Right Lung"],
                              options=[{"label": f" {v}", "value": k} for k, v in motor.TRAD_ESTRUCTURAS.items()]),
                html.Div(_boton("Segmentar", "xrv-btn-seg", "fa-solid fa-draw-polygon"), style={"marginTop": "10px"}),
            ], className="xrv-panel"),
        ], cols="minmax(0, 1fr) minmax(0, 1.2fr)"),
        _cargando(html.Div(id="xrv-seg-salida", style={"marginTop": "18px"})),
    ])


# ============================================================
# LAYOUT PRINCIPAL DEL MÓDULO
# ============================================================


def _tab(label, valor, hijos):
    return dcc.Tab(label=label, value=valor, className="teoria-tab", selected_className="teoria-tab-selected",
                   children=html.Div(hijos, className="xrv-tab-contenido"))


def mostrar_paper():
    return html.Div(
        [
            html.Div(
                [
                    html.Div(
                        [
                            html.Div("IMPLEMENTACIÓN DE PAPER · MIDL 2022", className="xrv-hero-etiqueta"),
                            html.H1(["TorchXRayVision: ", html.Span("IA para radiografía de tórax")],
                                    className="xrv-hero-titulo"),
                            html.P("Usamos los modelos reales del paper de Cohen et al. (2022) para analizar "
                                   "una radiografía paso a paso.", className="xrv-hero-sub"),
                        ],
                        style={"position": "relative", "zIndex": 2},
                    ),
                    html.I(className="fa-solid fa-lungs xrv-hero-icono"),
                ],
                className="xrv-hero",
            ),
            _selector_imagen(),
            dcc.Tabs(
                id="xrv-tabs", value="que", className="teoria-tabs",
                children=[
                    _tab("¿Qué es?", "que", tab_que_es()),
                    _tab("Preprocesamiento", "pre", tab_preproc()),
                    _tab("Diagnóstico IA", "clas", tab_clasificacion()),
                    _tab("¿Dónde mira la IA?", "sal", tab_saliencia()),
                    _tab("Segmentación", "seg", tab_segmentacion()),
                ],
            ),
        ],
        className="xrv-pagina",
    )


# ============================================================
# FIGURAS
# ============================================================


def _fig_barras(res: list[dict], titulo: str):
    validos = list(reversed([r for r in res if r["p"] is not None][:18]))
    fig = go.Figure(go.Bar(
        x=[r["p"] for r in validos], y=[r["es"] for r in validos], orientation="h",
        marker=dict(color=[ACENTO if r["p"] >= 0.5 else VERDE_CLARO for r in validos], line=dict(color=VERDE, width=1)),
        text=[f"{r['p']:.2f}" for r in validos], textposition="outside", cliponaxis=False,
        customdata=[[motor.DESCRIPCION_PATOLOGIAS.get(r["en"], "")] for r in validos],
        hovertemplate="<b>%{y}</b><br>p = %{x:.3f}<br>%{customdata[0]}<extra></extra>",
    ))
    fig.add_vline(x=0.5, line_dash="dash", line_color=ACENTO)
    fig.update_xaxes(range=[0, 1.08], title="Probabilidad")
    fig.update_layout(title=titulo)
    return _fig_base(fig, 520)


def _fig_heatmap(tabla: dict, patologias: list[str]):
    modelos = list(tabla)
    z = [[tabla[m].get(p) if tabla[m].get(p) is not None else np.nan for p in patologias] for m in modelos]
    texto = [["—" if np.isnan(v) else f"{v:.2f}" for v in fila] for fila in z]
    fig = go.Figure(go.Heatmap(
        z=z, x=[motor.traducir(p) for p in patologias], y=[motor.MODELOS[m]["nombre"] for m in modelos],
        colorscale=[[0, "#F1F7F3"], [0.5, "#9CC9B4"], [0.75, "#E9A23B"], [1, "#E07A5F"]],
        zmin=0, zmax=1, text=texto, texttemplate="%{text}", hoverongaps=False, colorbar=dict(title="p"),
        hovertemplate="<b>%{y}</b><br>%{x}: %{z:.3f}<extra></extra>",
    ))
    fig.update_layout(title="Mismo paciente, distintos modelos")
    fig.update_xaxes(tickangle=-40)
    return _fig_base(fig, 160 + 50 * len(modelos))


# ============================================================
# CALLBACKS
# ============================================================


def registrar_callbacks(app):

    @app.callback(
        Output("xrv-img", "data"), Output("xrv-miniatura", "src"), Output("xrv-info-imagen", "children"),
        Input("xrv-ejemplo", "value"), Input("xrv-upload", "contents"), State("xrv-upload", "filename"),
    )
    def seleccionar_imagen(ejemplo, contents, filename):
        if ctx.triggered_id == "xrv-upload" and contents:
            store = {"tipo": "upload", "contents": contents, "filename": filename}
        elif ejemplo:
            store = {"tipo": "ejemplo", "nombre": ejemplo}
        else:
            return None, None, ""
        try:
            lec = _lectura(store)
        except Exception as exc:
            return None, None, html.Div([html.I(className="fa-solid fa-circle-xmark"),
                                         f" No se pudo leer la imagen: {exc}"], className="xrv-verif error")
        h, w = lec["img"].shape
        datos = html.Div([html.Span(lec["nombre"]), html.Span(f"{lec['formato']} · {lec['bits']} bits · {w}×{h} px")])

        # Verificación: ¿es una radiografía de tórax? (segmentación anatómica)
        try:
            seg = _memo(("seg", _clave_imagen(store)), lambda: motor.segmentar(lec))
            v = motor.verificar_torax(seg)
        except Exception as exc:
            v = {"es_torax": True, "frontal": True}
            print(f"Verificación de tórax no disponible: {exc}")
        store["valida"] = bool(v["es_torax"])

        if not v["es_torax"]:
            estado = html.Div([
                html.I(className="fa-solid fa-circle-xmark"),
                html.Div([html.B("Esta imagen no es una radiografía de tórax."),
                          html.Div("No se detectaron pulmones. Los modelos del paper solo están entrenados con tórax "
                                   "frontales, así que el análisis está bloqueado. Sube otra imagen o elige un ejemplo.")]),
            ], className="xrv-verif error")
        elif not v["frontal"]:
            estado = html.Div([
                html.I(className="fa-solid fa-triangle-exclamation"),
                html.Div([html.B("Tórax detectado, pero no parece una proyección frontal."),
                          html.Div("Si es una placa lateral, los resultados pueden no ser fiables "
                                   "(los modelos se entrenaron con PA/AP).")]),
            ], className="xrv-verif warn")
        else:
            estado = html.Div([html.I(className="fa-solid fa-circle-check"),
                               html.Div([html.B("Radiografía de tórax verificada."),
                                         html.Div("Puedes usar todas las pestañas.")])],
                              className="xrv-verif ok")
        return store, motor.miniatura(lec, 520), html.Div([datos, estado])

    @app.callback(Output("xrv-pre-salida", "children"), Input("xrv-img", "data"), Input("xrv-tabs", "value"))
    def mostrar_preproceso(store, tab):
        if tab != "pre":
            return no_update
        try:
            lec = _lectura(store)
        except Exception as exc:
            return _aviso(str(exc))
        img = lec["img"]
        norm = motor.normalizar_xrv(img, lec["maxval"])
        crop = motor.recorte_central(norm)
        fin = motor.redimensionar(crop, 224)
        h, w = img.shape
        lado = min(h, w)
        recorte = max(h, w) - lado
        eje = "los lados" if w > h else "arriba y abajo" if h > w else "ningún lado"
        factor = lado / 224
        return html.Div([
            html.Div([
                _imagen_grande("Original", motor.miniatura(lec, 640),
                               f"Así llega la imagen: {lec['formato']} de {lec['bits']} bits, {w}×{h} px, "
                               f"valores de {img.min():.0f} a {img.max():.0f}."),
                _imagen_grande("1 · Escalada", motor.a_data_uri(motor.a_uint8(norm)),
                               f"Se ve igual porque solo cambia la escala numérica: ahora va de "
                               f"{norm.min():.0f} a {norm.max():.0f} (rango del paper [-1024, 1024])."),
                _imagen_grande("2 · Recortada", motor.a_data_uri(motor.a_uint8(crop)),
                               f"Se quitaron {recorte} px de {eje} para dejarla cuadrada ({lado}×{lado}) "
                               "sin deformar el tórax."),
                _imagen_grande("3 · Entrada del modelo", motor.a_data_uri(motor.a_uint8(fin)),
                               f"Reducida {factor:.1f} veces a 224×224 = 50 176 píxeles: es lo que realmente "
                               "«ve» la red. Se pierden detalles muy finos."),
            ], className="xrv-img-fila dos"),
        ])

    @app.callback(
        Output("xrv-clas-salida", "children"), Output("xrv-clas-store", "data"),
        Input("xrv-btn-clasificar", "n_clicks"), State("xrv-img", "data"), State("xrv-modelos", "value"),
        prevent_initial_call=True,
    )
    def clasificar(_n, store, modelos):
        if not modelos:
            return _aviso("Selecciona un modelo."), no_update
        if isinstance(modelos, str):
            modelos = [modelos]
        try:
            lec = _lectura(store)
        except Exception as exc:
            return _aviso(str(exc)), no_update
        clave_img = _clave_imagen(store)
        tabla, errores = {}, []
        for m in modelos:
            try:
                res = _memo(("clas", clave_img, m), lambda m=m: motor.clasificar(lec, m))
                tabla[m] = {r["en"]: r["p"] for r in res}
            except Exception as exc:
                errores.append(f"{motor.MODELOS[m]['nombre']}: {exc}")
        if not tabla:
            return _aviso("No se pudo ejecutar ningún modelo. " + " | ".join(errores), "error"), no_update

        principal = list(tabla)[0]
        res_p = _memo(("clas", clave_img, principal), lambda: motor.clasificar(lec, principal))
        validos = [r for r in res_p if r["p"] is not None]
        positivos = [r for r in validos if r["p"] >= 0.5]

        hijos = [
            html.Div([
                _kpi("Hallazgo más probable", validos[0]["es"] if validos else "—",
                     f"p = {validos[0]['p']:.2f}" if validos else "", ACENTO),
                _kpi("Sobre 0.5", str(len(positivos)), f"de {len(validos)} hallazgos"),
                _kpi("Modelo", motor.MODELOS[principal]["nombre"]),
            ], className="xrv-kpis"),
            _grid([
                html.Div(html.Img(src=motor.miniatura(lec, 640), className="xrv-img grande"),
                         className="xrv-img-card"),
                dcc.Graph(figure=_fig_barras(res_p, "Probabilidad de cada hallazgo"),
                          config={"displayModeBar": False}),
            ], cols="minmax(0, 1fr) minmax(0, 1.2fr)"),
            _analisis("Lectura del resultado", [
                (f"**Hallazgos sobre 0.5:** " + ", ".join(f"{r['es']} ({r['p']:.2f})" for r in positivos) + "."
                 if positivos else "**Ningún hallazgo supera 0.5:** el modelo considera la placa sin hallazgos "
                                   "claros entre los 18 que conoce."),
                (f"**Cerca del umbral:** " + ", ".join(f"{r['es']} ({r['p']:.2f})" for r in validos
                                                       if 0.35 <= r["p"] < 0.5) + ". Son dudosos: el modelo no está seguro."
                 if any(0.35 <= r["p"] < 0.5 for r in validos) else
                 "**Sin casos dudosos:** el resto de probabilidades están lejos de 0.5."),
                f"**Sin dato («—»):** {len(res_p) - len(validos)} hallazgos, porque el dataset de entrenamiento no "
                "los tenía etiquetados." if len(res_p) > len(validos) else
                "**Cobertura completa:** este modelo evalúa los 18 hallazgos.",
                "Prueba a cambiar de modelo: el mismo paciente recibe puntuaciones distintas según con qué hospital "
                "se entrenó la IA. Ese problema de comparación es el que motivó el paper.",
            ]),
        ]
        if errores:
            hijos.append(_aviso("Algunos modelos fallaron: " + " | ".join(errores), "error"))
        resumen = {
            "imagen": lec["nombre"], "modelo": motor.MODELOS[principal]["nombre"],
            "top": [(r["es"], round(r["p"], 3)) for r in validos[:6]],
            "modelos": [motor.MODELOS[m]["nombre"] for m in tabla],
        }
        return html.Div(hijos), resumen

    @app.callback(Output("xrv-gemini-salida", "children"),
                  Input("xrv-btn-gemini", "n_clicks"), State("xrv-clas-store", "data"), prevent_initial_call=True)
    def explicar_gemini(_n, resumen):
        if not resumen:
            return _aviso("Primero presiona «Analizar radiografía».")
        from modulos.gemini_rx import generar_texto_libre
        prompt = (
            "Eres docente de imagenología. Explica a un estudiante, en español y en máximo 160 palabras, estos "
            "resultados educativos del modelo TorchXRayVision: qué significa cada hallazgo principal, por qué "
            "las probabilidades no suman 100 % y que no es un diagnóstico. Usa viñetas cortas en Markdown.\n\n"
            f"Datos: {resumen}"
        )
        return dcc.Markdown(generar_texto_libre(prompt), className="xrv-md")

    @app.callback(Output("xrv-sal-salida", "children"),
                  Input("xrv-btn-saliencia", "n_clicks"), Input("xrv-sal-alpha", "value"),
                  State("xrv-img", "data"), State("xrv-sal-pat", "value"), prevent_initial_call=True)
    def generar_saliencia(_n, alpha, store, pat):
        try:
            lec = _lectura(store)
            if pat == "__top__":
                res = _memo(("clas", _clave_imagen(store), motor.MODELO_POR_DEFECTO), lambda: motor.clasificar(lec))
                pat = next(r["en"] for r in res if r["p"] is not None)
            r = _memo(("sal", _clave_imagen(store), pat),
                      lambda: motor.saliencia(lec, pat, motor.MODELO_POR_DEFECTO, "gradcam"))
        except Exception as exc:
            return _aviso(f"No se pudo generar el mapa: {exc}", "error")
        sup = _superponer(r["imagen"], r["mapa"], alpha)
        return html.Div([
            html.Div([
                _imagen_grande("Radiografía", motor.a_data_uri(motor.a_uint8(r["imagen"])),
                               "La imagen 224×224 que recibe la red."),
                _imagen_grande(f"{motor.traducir(pat)} · p = {r['p']:.2f}", motor.a_data_uri(sup),
                               "Rojo/amarillo = zonas que más influyeron · azul = poca influencia."),
            ], className="xrv-img-fila dos"),
            _analisis("Análisis del mapa", analizar_gradcam(r["mapa"], pat, r["p"])),
        ])

    COLORES_SEG = ["#E07A5F", "#3D7EA6", "#E9A23B", "#8E6C8A", "#4C9A8A", "#81B29A", "#F2CC8F",
                   "#B5838D", "#D62828", "#6D597A", "#2A9D8F", "#264653", "#F4A261", "#457B9D"]

    @app.callback(Output("xrv-seg-salida", "children"),
                  Input("xrv-btn-seg", "n_clicks"), Input("xrv-seg-estructuras", "value"),
                  State("xrv-img", "data"), prevent_initial_call=True)
    def segmentar(_n, visibles, store):
        try:
            lec = _lectura(store)
            r = _memo(("seg", _clave_imagen(store)), lambda: motor.segmentar(lec))
        except Exception as exc:
            return _aviso(f"No se pudo segmentar: {exc}", "error")
        alpha = 0.45
        img = motor.a_uint8(r["imagen"])[..., None].repeat(3, 2).astype(np.float32)
        leyenda = []
        for i, est in enumerate(r["estructuras"]):
            if est not in (visibles or []):
                continue
            col = np.array([int(COLORES_SEG[i % 14][k:k + 2], 16) for k in (1, 3, 5)], dtype=np.float32)
            m = r["mascaras"][i]
            img[m] = img[m] * (1 - alpha) + col * alpha
            leyenda.append(html.Span([html.Span(className="xrv-punto", style={"background": COLORES_SEG[i % 14]}),
                                      motor.TRAD_ESTRUCTURAS.get(est, est)], className="xrv-leyenda-item"))
        ict = motor.indice_cardiotoracico(r["mascaras"], r["estructuras"])
        if ict:
            y = ict["y_corazon"]
            c0, c1 = ict["corazon_x"]
            img[max(y - 2, 0):y + 2, c0:c1] = [224, 122, 95]
            yt = ict["y_torax"]
            t0, t1 = ict["torax_x"]
            img[max(yt - 2, 0):yt + 2, t0:t1] = [61, 126, 166]
        out = np.clip(img, 0, 255).astype(np.uint8)
        if ict:
            v = ict["ict"]
            gauge = go.Figure(go.Indicator(
                mode="gauge+number", value=v, number={"valueformat": ".2f"},
                title={"text": "Índice cardiotorácico"},
                gauge={"axis": {"range": [0.3, 0.8]}, "bar": {"color": OSCURO},
                       "steps": [{"range": [0.3, 0.5], "color": VERDE_CLARO}, {"range": [0.5, 0.8], "color": "#F4C7B8"}],
                       "threshold": {"line": {"color": ACENTO, "width": 4}, "value": 0.5}}))
            panel = [
                dcc.Graph(figure=_fig_base(gauge, 280), config={"displayModeBar": False}),
                html.Div(f"ICT = {ict['ancho_corazon']} px / {ict['ancho_torax']} px = {v:.2f}",
                         className="xrv-resultado"),
                _texto("Dentro de lo normal (≤ 0.50)." if v <= 0.5 else "Mayor a 0.50: sugiere cardiomegalia."),
                html.Div("Línea naranja = corazón · línea azul = tórax", className="xrv-sub"),
            ]
        else:
            panel = [_texto("No se detectaron corazón y pulmones: ¿es una radiografía de tórax frontal?")]
        return html.Div([
            _grid([
                html.Div([html.Img(src=motor.a_data_uri(out), className="xrv-img grande"),
                          html.Div(leyenda, className="xrv-leyenda")], className="xrv-img-card"),
                html.Div(panel, className="xrv-panel"),
            ], cols="minmax(0, 1.5fr) minmax(0, 1fr)"),
            _analisis("Análisis de la segmentación", analizar_segmentacion(r, ict)),
        ])
