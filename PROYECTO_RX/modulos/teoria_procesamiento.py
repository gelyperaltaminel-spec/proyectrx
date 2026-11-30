"""
Teoría del procesamiento digital de imágenes radiográficas
==========================================================

Ruta: /teoria-procesamiento  (va ANTES de Procesamiento y Análisis).

Explica, con su ecuación, EXACTAMENTE los métodos que aplica el módulo
Procesamiento (mismas funciones de modulos/procesamiento.py y misma
notación que las fichas «?» de modulos/contenido_procesamiento.py):

    Ajustes de intensidad : Brillo, Contraste, Brillo + Contraste, Gamma
    Ecualización          : GHE, CLAHE
    Filtros               : Gaussiano, Mediana, Bilateral, Sobel

Pestañas (solo 3):
    1. Métodos de la página   ← principal
    2. Histograma y CDF       (base para entender la ecualización)
    3. Métricas del Análisis  (lo que mide el módulo Análisis)
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from dash import Input, Output, dcc, html

from modulos import procesamiento as proc
from modulos import xrv_motor as motor
from modulos.contenido_procesamiento import FICHAS_FILTRO, FICHAS_METODO
from modulos.videos_educativos import bloque_videos
from modulos.paper_torchxrayvision import (
    ACENTO, AZUL, OSCURO, VERDE, VERDE_CLARO,
    _card, _fig_base, _formula, _grid, _kpi, _md,
)

# ============================================================
# CATÁLOGO DE MÉTODOS (mismo orden que el módulo Procesamiento)
# ============================================================
# param: (etiqueta, mín, máx, paso, valor de demostración)

METODOS = {
    "brillo": {
        "grupo": "Ajustes de intensidad", "icono": "fa-solid fa-sun",
        "formula": [r"$$g(x,y)=\mathrm{clip}\big(f(x,y)+b,\;0,\;255\big)$$"],
        "variables": "- $f$: nivel de gris original (0–255)\n- $b$: brillo del slider (−255 a 255)\n"
                     "- $g$: nivel de gris resultante\n- clip: recorta a 0–255",
        "cuando": "La placa salió muy oscura o muy clara (sub/sobreexposición leve).",
        "params": [("Brillo b", -150, 150, 5, 60)],
        "ayuda": "curva",
    },
    "contraste": {
        "grupo": "Ajustes de intensidad", "icono": "fa-solid fa-circle-half-stroke",
        "formula": [r"$$g(x,y)=\mathrm{clip}\big(c\cdot f(x,y),\;0,\;255\big)$$"],
        "variables": "- $c$: factor de contraste (0.1–3)\n- $c>1$ estira el histograma (más contraste)\n"
                     "- $c<1$ lo comprime (menos contraste)",
        "cuando": "La imagen se ve «plana» o lavada, con grises muy parecidos.",
        "params": [("Contraste c", 0.1, 3.0, 0.1, 1.6)],
        "ayuda": "curva",
    },
    "brillo_contraste": {
        "grupo": "Ajustes de intensidad", "icono": "fa-solid fa-sliders",
        "formula": [r"$$g_1=\mathrm{clip}(f+b,\,0,\,255)$$", r"$$g=\mathrm{clip}(c\cdot g_1,\,0,\,255)$$"],
        "variables": "- Primero se suma el **brillo** $b$ y luego se multiplica por el **contraste** $c$.\n"
                     "- El orden importa: el recorte intermedio de $g_1$ cambia el resultado.",
        "cuando": "Necesitas corregir luminosidad y separación de tonos a la vez.",
        "params": [("Brillo b", -150, 150, 5, -30), ("Contraste c", 0.1, 3.0, 0.1, 1.4)],
        "ayuda": "curva",
    },
    "ghe": {
        "grupo": "Ecualización", "icono": "fa-solid fa-chart-simple",
        "formula": [r"$$p(k)=\frac{h(k)}{N}\qquad \mathrm{CDF}(k)=\sum_{j=0}^{k}p(j)$$",
                    r"$$g=255\cdot\mathrm{CDF}\big(f\big)$$"],
        "variables": "- $h(k)$: número de píxeles con nivel $k$ · $N$: total de píxeles\n"
                     "- La **CDF** se usa como curva de transferencia: reparte los grises por todo el rango",
        "cuando": "Bajo contraste global: quieres aprovechar automáticamente todo el rango 0–255.",
        "params": [],
        "ayuda": "curva",
    },
    "clahe": {
        "grupo": "Ecualización", "icono": "fa-solid fa-border-all",
        "formula": [r"$$h'(k)=\min\big(h(k),\beta\big)+\tfrac{\text{exceso}}{256}$$",
                    r"$$g=255\cdot\mathrm{CDF}_{h'}(f)\ \text{ en cada región}$$"],
        "variables": "- La imagen se divide en $n\\times n$ **regiones** (TileGrid)\n"
                     "- $\\beta$ = **ClipLimit**: recorta el histograma para no amplificar el ruido\n"
                     "- Las regiones se unen con **interpolación bilineal**",
        "cuando": "Quieres ver detalle local (pulmón y mediastino a la vez) sin «quemar» la imagen.",
        "params": [("ClipLimit β", 0.5, 10, 0.5, 2.0), ("TileGrid n", 2, 16, 1, 8)],
        "ayuda": "regiones",
    },
    "gamma": {
        "grupo": "Ajustes de intensidad", "icono": "fa-solid fa-wave-square",
        "formula": [r"$$g=255\cdot\left(\frac{f}{255}\right)^{\gamma}$$"],
        "variables": "- $\\gamma<1$: **aclara** las sombras (realza el pulmón)\n"
                     "- $\\gamma>1$: **oscurece** y realza zonas claras (hueso)\n"
                     "- $\\gamma=1$: sin cambio. Es una curva **no lineal**",
        "cuando": "Quieres realzar zonas oscuras o claras sin saturar como el brillo.",
        "params": [("Gamma γ", 0.1, 3.0, 0.1, 0.5)],
        "ayuda": "curva",
    },
    "Gaussiano": {
        "grupo": "Filtros", "icono": "fa-solid fa-droplet",
        "formula": [r"$$w(s,t)=e^{-\frac{s^2+t^2}{2\sigma^2}}\qquad g=\frac{\sum w\cdot f}{\sum w}$$",
                    r"$$\sigma=0.3\left(\tfrac{k-1}{2}-1\right)+0.8$$"],
        "variables": "- Promedio **ponderado** de los vecinos en una ventana $k\\times k$\n"
                     "- Los vecinos cercanos pesan más ($w$ con forma de campana)\n"
                     "- $\\sigma$ se calcula del tamaño $k$ (igual que OpenCV)",
        "cuando": "Imagen granulada por ruido cuántico (bajo mAs).",
        "params": [("Tamaño del kernel k", 3, 15, 2, 5)],
        "ayuda": "kernel", "ruido": "gauss",
    },
    "Mediana": {
        "grupo": "Filtros", "icono": "fa-solid fa-filter",
        "formula": [r"$$g(x,y)=\operatorname{mediana}\{\,f(q)\;:\;q\in\text{vecindad }k\times k\,\}$$"],
        "variables": "- Ordena los $k\\times k$ vecinos y toma el **valor central**\n"
                     "- Es **no lineal**: ignora valores extremos aislados",
        "cuando": "Puntos blancos/negros aislados (ruido «sal y pimienta», píxeles muertos).",
        "params": [("Tamaño de la ventana k", 3, 9, 2, 3)],
        "ayuda": "kernel", "ruido": "sp",
    },
    "Bilateral": {
        "grupo": "Filtros", "icono": "fa-solid fa-layer-group",
        "formula": [r"$$w=e^{-\frac{d^2}{2\sigma_s^2}}\cdot e^{-\frac{\Delta I^2}{2\sigma_c^2}}"
                    r"\qquad g=\frac{\sum w\cdot f}{\sum w}$$"],
        "variables": "- $d$: distancia al píxel central · $\\Delta I$: diferencia de intensidad\n"
                     "- Si el vecino es muy distinto (un **borde**), pesa poco → el borde se conserva\n"
                     "- $\\sigma_s=k/2$, $\\sigma_c=0.05$",
        "cuando": "Quieres quitar ruido pero conservar los contornos de órganos y huesos.",
        "params": [("Diámetro d", 3, 15, 2, 7)],
        "ayuda": "kernel", "ruido": "gauss",
    },
    "Sobel": {
        "grupo": "Filtros", "icono": "fa-solid fa-draw-polygon",
        "formula": [r"$$G_x=\begin{bmatrix}-1&0&1\\-2&0&2\\-1&0&1\end{bmatrix}*f"
                    r"\qquad G_y=\begin{bmatrix}-1&-2&-1\\0&0&0\\1&2&1\end{bmatrix}*f$$",
                    r"$$|\nabla f|=\sqrt{G_x^2+G_y^2}$$"],
        "variables": "- $G_x$, $G_y$: cambio de intensidad en horizontal y vertical (derivadas)\n"
                     "- La magnitud es alta donde hay **bordes**",
        "cuando": "Quieres resaltar contornos: costillas, silueta cardiaca, diafragma.",
        "params": [("Apertura k", 1, 7, 2, 3)],
        "ayuda": "kernel",
    },
}

GRUPOS = ["Ajustes de intensidad", "Ecualización", "Filtros"]
ORDEN = ["brillo", "contraste", "brillo_contraste", "gamma", "ghe", "clahe",
         "Gaussiano", "Mediana", "Bilateral", "Sobel"]


def _ficha_colega(clave):
    return FICHAS_METODO.get(clave) or FICHAS_FILTRO.get(clave) or {}


# ============================================================
# IMAGEN DE TRABAJO
# ============================================================

_cache = {}


def _imagen(lado=512) -> np.ndarray:
    if lado not in _cache:
        lec = motor.leer_ejemplo("MPX1054_synpic37657.png")
        arr = motor.a_uint8(lec["img"], (0, lec["maxval"]))
        arr = motor.recorte_central(arr)
        _cache[lado] = np.clip(motor.redimensionar(arr.astype(np.float32), lado), 0, 255).astype(np.uint8)
    return _cache[lado]


def _uri(a):
    return motor.a_data_uri(np.clip(a, 0, 255).astype(np.uint8))


def _con_ruido(f, tipo):
    rng = np.random.default_rng(3)
    if tipo == "gauss":
        return np.clip(f + rng.normal(0, 18, f.shape), 0, 255).astype(np.uint8)
    if tipo == "sp":
        g = f.copy()
        m = rng.random(f.shape)
        g[m < 0.03] = 0
        g[m > 0.97] = 255
        return g
    return f


def aplicar(clave, f, p1, p2):
    """Aplica el método con las MISMAS funciones del módulo Procesamiento."""
    if clave == "brillo":
        return proc.ajustar_brillo(f, p1)
    if clave == "contraste":
        return proc.ajustar_contraste(f, p1)
    if clave == "brillo_contraste":
        return proc.aplicar_brillo_y_contraste(f, p1, p2)
    if clave == "gamma":
        return proc.aplicar_gamma(f, p1)
    if clave == "ghe":
        return proc.ecualizar_histograma(f)
    if clave == "clahe":
        return proc.ecualizar_clahe(f, p1, p2)
    return proc.aplicar_filtro(f, clave, proc.normalizar_kernel(clave, p1))


# ============================================================
# AYUDAS VISUALES
# ============================================================


def _fig_curva(clave, f, p1, p2):
    r = np.arange(256, dtype=np.uint8)
    if clave == "ghe":
        h, _ = np.histogram(f, bins=256, range=(0, 256))
        T = 255 * np.cumsum(h) / h.sum()
        titulo = "Curva aplicada: T(r) = 255 · CDF(r)"
    else:
        T = aplicar(clave, r[None, :], p1, p2)[0]
        titulo = "Curva de transferencia: entrada → salida"
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=r, y=r, name="sin cambio", line=dict(color="#B7C4BD", dash="dot")))
    fig.add_trace(go.Scatter(x=r, y=T, name="método", line=dict(color=ACENTO, width=4)))
    fig.update_layout(title=titulo, xaxis_title="nivel de entrada f", yaxis_title="nivel de salida g",
                      legend=dict(orientation="h", y=-0.3))
    fig.update_xaxes(range=[0, 255])
    fig.update_yaxes(range=[0, 260])
    return dcc.Graph(figure=_fig_base(fig, 330), config={"displayModeBar": False})


def _matriz(m: np.ndarray, dec: int, titulo: str):
    mx = float(np.abs(m).max()) or 1.0
    filas = []
    for fila in m:
        celdas = []
        for v in fila:
            t = abs(v) / mx
            color = (f"rgba(31,90,72,{0.15 + 0.8 * t:.2f})" if v >= 0 else f"rgba(192,83,58,{0.15 + 0.8 * t:.2f})")
            celdas.append(html.Td(f"{v:.{dec}f}" if dec else f"{int(v)}",
                                  style={"background": color, "color": "white" if t > 0.55 else OSCURO}))
        filas.append(html.Tr(celdas))
    return html.Div([html.Div(titulo, className="xrv-etiqueta"), html.Table(filas, className="tp-kernel")])


def _kernel(clave, k):
    k = proc.normalizar_kernel(clave, k)
    if clave == "Gaussiano":
        s = 0.3 * ((k - 1) * 0.5 - 1) + 0.8
        ax = np.arange(k) - k // 2
        g = np.exp(-(ax[:, None] ** 2 + ax[None, :] ** 2) / (2 * s ** 2))
        m, dec, t = g / g.sum(), 3, f"Pesos del kernel {k}×{k} (σ = {s:.2f}; suman 1)"
    elif clave == "Mediana":
        m, dec, t = np.ones((k, k)), 0, f"Ventana {k}×{k}: se ordenan {k * k} valores y se toma el del medio"
    elif clave == "Bilateral":
        ax = np.arange(k) - k // 2
        s = max(k / 2.0, 1.0)
        g = np.exp(-(ax[:, None] ** 2 + ax[None, :] ** 2) / (2 * s ** 2))
        m, dec, t = g / g.sum(), 3, f"Peso espacial {k}×{k} (el de intensidad cambia en cada píxel)"
    else:
        sv, dv = proc._kernels_sobel(k)
        m, dec, t = np.outer(sv, dv), 0, f"Kernel Gx de Sobel (apertura {k})"
    if m.shape[0] > 9:
        c = m.shape[0] // 2
        m = m[c - 4:c + 5, c - 4:c + 5]
        t += " · se muestra el centro 9×9"
    return _matriz(m, dec, t)


def _regiones(f, n):
    """Dibuja la rejilla de regiones de CLAHE sobre la imagen."""
    rgb = np.repeat(f[..., None], 3, axis=2).copy()
    h, w = f.shape
    for i in range(1, n):
        rgb[int(i * h / n), :] = [224, 122, 95]
        rgb[:, int(i * w / n)] = [224, 122, 95]
    return html.Div([html.Div(f"La imagen se divide en {n}×{n} = {n * n} regiones", className="xrv-etiqueta"),
                     html.Img(src=_uri(rgb), className="xrv-img", style={"maxHeight": "300px"})],
                    className="xrv-img-card")


def _hist(f, g):
    fig = go.Figure()
    for a, n, c in [(f, "antes (f)", VERDE), (g, "después (g)", ACENTO)]:
        h, _ = np.histogram(a, bins=64, range=(0, 256))
        fig.add_trace(go.Scatter(x=np.arange(2, 256, 4), y=h, name=n, mode="lines", fill="tozeroy",
                                 line=dict(color=c, width=2)))
    fig.update_layout(title="Histograma: cómo se redistribuyen los niveles de gris",
                      legend=dict(orientation="h", y=-0.3), xaxis_title="nivel de gris", yaxis_title="nº de píxeles")
    fig.update_xaxes(range=[0, 255])
    return dcc.Graph(figure=_fig_base(fig, 280), config={"displayModeBar": False})


# ============================================================
# PESTAÑA 1 · MÉTODOS DE LA PÁGINA
# ============================================================


def _selector_metodos():
    bloques = []
    for grupo in GRUPOS:
        bloques.append(html.Div([
            html.Div(grupo, className="tp-grupo"),
            dcc.RadioItems(
                id={"tipo": "tp-sel", "g": grupo}, value="brillo" if grupo == GRUPOS[0] else None,
                className="tp-pildoras", inline=True,
                options=[{"label": html.Span([html.I(className=METODOS[k]["icono"]), " ",
                                              _ficha_colega(k).get("titulo", k)]), "value": k}
                         for k in ORDEN if METODOS[k]["grupo"] == grupo]),
        ]))
    return html.Div(bloques, className="tp-selector")


def tab_metodos():
    return html.Div([
        _md("Elige un método: verás **qué ecuación aplica**, para qué sirve y su efecto real sobre una "
            "radiografía. Son las mismas operaciones del módulo **Procesamiento**."),
        _selector_metodos(),
        dcc.Store(id="tp-metodo", data="brillo"),
        html.Div(id="tp-ficha"),
        html.Div([
            html.Div(id="tp-p1-caja", children=[html.Div(id="tp-p1-label", className="xrv-etiqueta"),
                                                dcc.Slider(id="tp-p1", min=0, max=1, value=0.5,
                                                           tooltip={"placement": "bottom", "always_visible": True})]),
            html.Div(id="tp-p2-caja", children=[html.Div(id="tp-p2-label", className="xrv-etiqueta"),
                                                dcc.Slider(id="tp-p2", min=0, max=1, value=0.5,
                                                           tooltip={"placement": "bottom", "always_visible": True})]),
            dcc.Checklist(id="tp-ruido", value=["si"], className="xrv-checklist inline", inline=True,
                          options=[{"label": " Añadir ruido a la imagen de prueba (para ver si el filtro lo quita)",
                                    "value": "si"}]),
        ], className="xrv-panel tp-controles"),
        html.Div(id="tp-resultado"),
        html.Div(dcc.Link(html.Button([html.I(className="fa-solid fa-sliders", style={"marginRight": "8px"}),
                                       "Aplicarlo a mis radiografías en Procesamiento →"], className="xrv-boton"),
                          href="/procesamiento"), style={"marginTop": "18px"}),
    ])


# ============================================================
# PESTAÑA 2 · HISTOGRAMA Y CDF
# ============================================================


def tab_histograma():
    return html.Div([
        _grid([
            _card("La imagen es una tabla de números", [
                _formula(r"$$f(x,y)\in\{0,1,\dots,255\}$$"),
                _md("Cada píxel guarda un nivel de gris: 0 = negro, 255 = blanco. En radiografía, **más "
                    "atenuación → menos fotones → más blanco** (hueso)."),
            ], "fa-solid fa-table-cells"),
            _card("Histograma", [
                _formula(r"$$h(k)=n_k\qquad p(k)=\frac{n_k}{N}$$"),
                _md("Cuenta **cuántos** píxeles tienen cada nivel $k$. Resume el brillo (posición) y el "
                    "contraste (ancho) de la imagen."),
            ], "fa-solid fa-chart-column"),
            _card("Distribución acumulada (CDF)", [
                _formula(r"$$\mathrm{CDF}(k)=\sum_{j=0}^{k}p(j)$$"),
                _md("Es la curva que usan **GHE** y **CLAHE** para repartir los grises."),
            ], "fa-solid fa-chart-area"),
        ]),
        _md("Pasa el cursor por la radiografía para ver el valor $f(x,y)$ de cada píxel:"),
        _grid([dcc.Graph(id="tp-heat", config={"displayModeBar": False}),
               dcc.Graph(id="tp-hist-cdf", config={"displayModeBar": False})], cols="minmax(0,1fr) minmax(0,1.3fr)"),
    ])


# ============================================================
# PESTAÑA 3 · MÉTRICAS DEL ANÁLISIS
# ============================================================


def tab_metricas():
    return html.Div([
        _md("El módulo **Análisis** compara la imagen original $f$ con la procesada $g$ usando estas medidas:"),
        _grid([
            _card("Media y desviación estándar", [
                _formula(r"$$\mu=\frac{1}{N}\sum f\qquad \sigma=\sqrt{\frac{1}{N}\sum (f-\mu)^2}$$"),
                _md("$\\mu$ = brillo medio · $\\sigma$ = contraste global."),
            ], "fa-solid fa-calculator"),
            _card("MSE y PSNR", [
                _formula(r"$$\text{MSE}=\frac{1}{N}\sum (f-g)^2\qquad \text{PSNR}=10\log_{10}\frac{255^2}{\text{MSE}}$$"),
                _md("Cuánto cambió la imagen. PSNR > 30 dB: cambio leve; < 20 dB: fuerte."),
            ], "fa-solid fa-not-equal"),
            _card("SSIM", [
                _formula(r"$$\text{SSIM}=\frac{(2\mu_f\mu_g+C_1)(2\sigma_{fg}+C_2)}{(\mu_f^2+\mu_g^2+C_1)"
                         r"(\sigma_f^2+\sigma_g^2+C_2)}$$"),
                _md("Similitud de **estructura** (1 = igual). Se parece a cómo lo percibe el ojo."),
            ], "fa-solid fa-clone"),
            _card("Entropía", [
                _formula(r"$$H=-\sum_k p(k)\log_2 p(k)$$"),
                _md("Cantidad de información o variedad de grises (máximo 8 bits)."),
            ], "fa-solid fa-dice"),
        ]),
        _md("Prueba: mueve $\\gamma$ y mira cómo cambian las métricas."),
        html.Div([html.Div("γ", className="xrv-etiqueta"),
                  dcc.Slider(id="tp-m-gamma", min=0.2, max=3, step=0.1, value=1.5,
                             tooltip={"placement": "bottom", "always_visible": True})],
                 className="xrv-panel", style={"maxWidth": "520px"}),
        html.Div(id="tp-m-kpis", className="xrv-kpis"),
    ])


# ============================================================
# LAYOUT
# ============================================================


def mostrar_teoria_procesamiento():
    pestanas = [("Métodos de la página", "met", tab_metodos()),
                ("Histograma y CDF", "hist", tab_histograma()),
                ("Métricas del Análisis", "m", tab_metricas())]
    return html.Div([
        html.Div([
            html.Div([
                html.Div("TEORÍA · PROCESAMIENTO DIGITAL", className="xrv-hero-etiqueta"),
                html.H1(["¿Qué le hace cada método ", html.Span("a tu radiografía?")], className="xrv-hero-titulo"),
                html.P("Antes de aplicar, entiende: cada método de la página con su ecuación, sus variables y "
                       "su efecto real.", className="xrv-hero-sub"),
            ], style={"position": "relative", "zIndex": 2}),
            html.I(className="fa-solid fa-square-root-variable xrv-hero-icono"),
        ], className="xrv-hero"),
        dcc.Tabs(id="tp-tabs", value="met", className="teoria-tabs", children=[
            dcc.Tab(label=l, value=v, className="teoria-tab", selected_className="teoria-tab-selected",
                    children=html.Div(c, className="xrv-tab-contenido")) for l, v, c in pestanas]),
    ], className="xrv-pagina")


# ============================================================
# CALLBACKS
# ============================================================


def registrar_callbacks(app):
    from dash import ALL, State, ctx, no_update

    # Un solo método seleccionado entre los 3 grupos de botones
    @app.callback(Output({"tipo": "tp-sel", "g": ALL}, "value"), Output("tp-metodo", "data"),
                  Input({"tipo": "tp-sel", "g": ALL}, "value"), State("tp-metodo", "data"),
                  prevent_initial_call=True)
    def elegir(valores, actual):
        trig = ctx.triggered_id
        if not trig:
            return no_update, no_update
        grupo = trig["g"]
        nuevo = valores[GRUPOS.index(grupo)]
        if not nuevo or nuevo == actual:
            return no_update, no_update
        return [nuevo if g == grupo else None for g in GRUPOS], nuevo

    # Ficha del método + configuración de sliders
    @app.callback(Output("tp-ficha", "children"),
                  Output("tp-p1", "min"), Output("tp-p1", "max"), Output("tp-p1", "step"), Output("tp-p1", "value"),
                  Output("tp-p1-label", "children"), Output("tp-p1-caja", "style"),
                  Output("tp-p2", "min"), Output("tp-p2", "max"), Output("tp-p2", "step"), Output("tp-p2", "value"),
                  Output("tp-p2-label", "children"), Output("tp-p2-caja", "style"),
                  Output("tp-ruido", "style"),
                  Output("tp-p1", "marks"), Output("tp-p2", "marks"),
                  Input("tp-metodo", "data"))
    def ficha(clave):
        m = METODOS[clave]
        col = _ficha_colega(clave)
        cuerpo = html.Div([
            html.Div([html.I(className=m["icono"] + " tp-ficha-icono"),
                      html.Div([html.Div(m["grupo"].upper(), className="xrv-etiqueta"),
                                html.H2(col.get("titulo", clave), className="tp-ficha-titulo")])],
                     className="tp-ficha-head"),
            html.P(col.get("que_hace", ""), className="xrv-texto"),
            _grid([
                html.Div([html.Div("Ecuación que se aplica", className="xrv-etiqueta")] +
                         [_formula(f) for f in m["formula"]] +
                         [html.Div("Significado", className="xrv-etiqueta"), _md(m["variables"])]),
                html.Div([
                    html.Div("¿Cuándo usarlo?", className="xrv-etiqueta"), html.P(m["cuando"], className="xrv-texto"),
                    html.Div("Ventaja", className="xrv-etiqueta"), html.P(col.get("ventaja", ""), className="xrv-texto"),
                    html.Div("Limitación", className="xrv-etiqueta"), html.P(col.get("limitacion", ""), className="xrv-texto"),
                ], className="tp-ficha-lado"),
            ], cols="minmax(0, 1.4fr) minmax(0, 1fr)"),
            bloque_videos("ecualizacion") if clave in ("ghe", "clahe") else
            bloque_videos("filtros") if m["grupo"] == "Filtros" else None,
        ], className="tp-ficha", id=f"tp-ficha-{clave}")   # id distinto por método → MathJax se redibuja

        salida = [cuerpo]
        oculto, visible = {"display": "none"}, {"display": "block"}
        ps = m["params"]
        for i in range(2):
            if i < len(ps):
                et, mn, mx, paso, v = ps[i]
                salida += [mn, mx, paso, v, et, visible]
            else:
                salida += [0, 1, 0.1, 0.5, "", oculto]
        salida.append(visible if m.get("ruido") else oculto)
        for i in range(2):
            if i < len(ps):
                mn, mx = ps[i][1], ps[i][2]
                salida.append({mn: str(mn), mx: str(mx)})
            else:
                salida.append({})
        return salida

    @app.callback(Output("tp-resultado", "children"),
                  Input("tp-metodo", "data"), Input("tp-p1", "value"), Input("tp-p2", "value"),
                  Input("tp-ruido", "value"))
    def resultado(clave, p1, p2, ruido):
        m = METODOS[clave]
        f = _imagen()
        if m.get("ruido") and ruido:
            f = _con_ruido(f, m["ruido"])
        g = aplicar(clave, f, p1, p2)
        if m["ayuda"] == "curva":
            ayuda = _fig_curva(clave, f, p1, p2)
        elif m["ayuda"] == "regiones":
            ayuda = _regiones(f, int(p2 or 8))
        else:
            ayuda = _kernel(clave, p1)
        imgs = html.Div([
            html.Div([html.Div("Antes · f", className="xrv-etiqueta"),
                      html.Img(src=_uri(f), className="xrv-img grande")], className="xrv-img-card"),
            html.Div([html.Div("Después · g", className="xrv-etiqueta"),
                      html.Img(src=_uri(g), className="xrv-img grande")], className="xrv-img-card"),
        ], className="xrv-img-fila dos")
        return html.Div([
            imgs,
            _grid([html.Div(ayuda, className="xrv-panel"), html.Div(_hist(f, g), className="xrv-panel")],
                  cols="minmax(0, 1fr) minmax(0, 1.2fr)"),
        ], style={"marginTop": "16px"})

    @app.callback(Output("tp-heat", "figure"), Output("tp-hist-cdf", "figure"), Input("tp-tabs", "value"))
    def histograma(tab):
        if tab != "hist":
            return no_update, no_update
        f = _imagen(160)
        heat = go.Figure(go.Heatmap(z=f, colorscale="gray", showscale=False,
                                    hovertemplate="x=%{x}, y=%{y}<br>f(x,y) = %{z}<extra></extra>"))
        heat.update_yaxes(autorange="reversed", scaleanchor="x", showticklabels=False)
        heat.update_xaxes(showticklabels=False)
        heat.update_layout(title="f(x,y)")
        h, _ = np.histogram(f, bins=256, range=(0, 256))
        p = h / h.sum()
        hc = go.Figure()
        hc.add_trace(go.Bar(x=np.arange(256), y=p, name="p(k)", marker_color=VERDE_CLARO, marker_line_width=0))
        hc.add_trace(go.Scatter(x=np.arange(256), y=np.cumsum(p), name="CDF", yaxis="y2",
                                line=dict(color=ACENTO, width=3)))
        hc.update_layout(title="Histograma p(k) y CDF", bargap=0,
                         yaxis2=dict(overlaying="y", side="right", range=[0, 1.02], title="CDF"),
                         legend=dict(orientation="h", y=-0.25))
        return _fig_base(heat, 380), _fig_base(hc, 380)

    @app.callback(Output("tp-m-kpis", "children"), Input("tp-m-gamma", "value"))
    def metricas(gm):
        from modulos.analisis import calcular_metricas_calidad
        f = _imagen()
        g = proc.aplicar_gamma(f, gm)
        m = calcular_metricas_calidad(f, g)
        return [_kpi("μ (media)", f"{f.mean():.1f} → {g.mean():.1f}", "brillo"),
                _kpi("σ (contraste)", f"{f.std():.1f} → {g.std():.1f}", ""),
                _kpi("MSE", f"{m['mse']:.1f}", "", ACENTO),
                _kpi("PSNR", "∞" if m["psnr"] == float("inf") else f"{m['psnr']:.1f} dB", ""),
                _kpi("SSIM", f"{m['ssim']:.3f}", "1 = igual", AZUL),
                _kpi("Entropía", f"{m['entropia_original']:.2f} → {m['entropia_procesada']:.2f}", "bits")]
