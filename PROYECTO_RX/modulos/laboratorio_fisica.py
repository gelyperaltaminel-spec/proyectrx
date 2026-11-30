"""
Laboratorio interactivo de física de Rayos X
============================================

Ruta: /laboratorio

Cada simulador muestra la FÓRMULA, el SIGNIFICADO de cada variable y un
resultado que cambia en vivo al mover los controles.

    1. Atenuación (Beer-Lambert) y capa hemirreductora
    2. Espectro del tubo (Kramers + líneas características del W + filtración)
    3. Ley del inverso del cuadrado y compensación de mAs
    4. Contraste del sujeto vs kVp
    5. Ruido cuántico (Poisson), SNR y CNR
    6. Digitalización: profundidad de bits y muestreo (Nyquist)

Los coeficientes μ/ρ provienen de las tablas NIST XCOM (valores redondeados)
y se interpolan en escala log-log.
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
from dash import Input, Output, dcc, html

from modulos import xrv_motor as motor
from modulos.paper_torchxrayvision import (
    ACENTO, AMBAR, AZUL, OSCURO, VERDE, VERDE_CLARO,
    _aviso, _card, _concepto, _fig_base, _formula, _grid, _kpi, _md,
)

# ============================================================
# DATOS FÍSICOS (NIST XCOM, μ/ρ en cm²/g)
# ============================================================

ENERGIAS = np.array([20, 30, 40, 50, 60, 80, 100, 150], dtype=float)

MATERIALES = {
    "tejido": {"nombre": "Tejido blando", "rho": 1.06,
               "mu_rho": [0.8096, 0.3756, 0.2683, 0.2269, 0.2059, 0.1837, 0.1707, 0.1505], "color": ACENTO},
    "hueso": {"nombre": "Hueso cortical", "rho": 1.92,
              "mu_rho": [4.001, 1.331, 0.6655, 0.4242, 0.3148, 0.2229, 0.1855, 0.1480], "color": OSCURO},
    "grasa": {"nombre": "Grasa", "rho": 0.95,
              "mu_rho": [0.5869, 0.3086, 0.2318, 0.2003, 0.1846, 0.1663, 0.1550, 0.1370], "color": AMBAR},
    "pulmon": {"nombre": "Pulmón (aireado)", "rho": 0.26,
               "mu_rho": [0.8205, 0.3790, 0.2688, 0.2264, 0.2048, 0.1823, 0.1693, 0.1492], "color": AZUL},
    "aluminio": {"nombre": "Aluminio", "rho": 2.699,
                 "mu_rho": [3.441, 1.128, 0.5685, 0.3681, 0.2778, 0.2018, 0.1704, 0.1378], "color": "#8E6C8A"},
    "plomo": {"nombre": "Plomo", "rho": 11.35,
              "mu_rho": [86.36, 30.32, 14.36, 8.041, 5.021, 2.419, 5.549, 2.014], "color": "#555"},
}


def mu(material: str, energia: float) -> float:
    """Coeficiente lineal μ (cm⁻¹) interpolado log-log."""
    m = MATERIALES[material]
    E = np.clip(energia, ENERGIAS[0], ENERGIAS[-1])
    if material == "plomo":
        # Borde K del plomo en 88 keV: interpolar por tramos
        if E < 88:
            xs, ys = ENERGIAS[:6], np.array(m["mu_rho"][:6])
        else:
            xs, ys = np.array([88.0, 100, 150]), np.array([7.68, 5.549, 2.014])
        E = np.clip(E, xs[0], xs[-1])
    else:
        xs, ys = ENERGIAS, np.array(m["mu_rho"])
    return float(np.exp(np.interp(np.log(E), np.log(xs), np.log(ys)))) * m["rho"]


# ============================================================
# 1 · ATENUACIÓN
# ============================================================


def sim_atenuacion():
    return _card("1 · Atenuación del haz: ley de Beer-Lambert", [
        _grid([
            html.Div([
                _formula(r"$$I = I_0\,e^{-\mu x}$$"),
                _formula(r"$$\text{CHR}=\frac{\ln 2}{\mu}\qquad \mu = \left(\frac{\mu}{\rho}\right)\rho$$"),
                _md("- $I_0$: intensidad que entra · $I$: intensidad que sale\n"
                    "- $\\mu$: coeficiente de atenuación lineal (cm⁻¹), depende del **material** y la **energía**\n"
                    "- $x$: espesor atravesado (cm)\n"
                    "- **CHR** (capa hemirreductora): espesor que reduce el haz a la mitad"),
                html.Div("Materiales", className="xrv-etiqueta"),
                dcc.Checklist(id="lab-at-mat", value=["tejido", "hueso", "pulmon"], inline=True,
                              className="xrv-checklist inline",
                              options=[{"label": f" {v['nombre']}", "value": k} for k, v in MATERIALES.items()]),
                html.Div("Energía del fotón (keV)", className="xrv-etiqueta"),
                dcc.Slider(id="lab-at-E", min=20, max=150, step=5, value=60,
                           marks={20: "20", 60: "60", 100: "100", 150: "150"},
                           tooltip={"placement": "bottom", "always_visible": True}),
                html.Div("Espesor (cm)", className="xrv-etiqueta"),
                dcc.Slider(id="lab-at-x", min=0.5, max=30, step=0.5, value=10,
                           marks={1: "1", 10: "10", 20: "20", 30: "30"},
                           tooltip={"placement": "bottom", "always_visible": True}),
            ]),
            html.Div([dcc.Graph(id="lab-at-fig", config={"displayModeBar": False}), html.Div(id="lab-at-tabla")]),
        ], cols="minmax(0, 1fr) minmax(0, 1.3fr)"),
        _concepto("¿Por qué el hueso se ve blanco?",
                  "El hueso tiene **mayor densidad** ($\\rho$) y **mayor número atómico efectivo** (Ca, P). "
                  "El efecto fotoeléctrico crece como $\\tau \\propto Z^3/E^3$, así que a baja energía el hueso "
                  "atenúa muchísimo más que el tejido blando: llegan menos fotones al detector → zona clara."),
    ], "fa-solid fa-wave-square")


# ============================================================
# 2 · ESPECTRO
# ============================================================


def espectro(kvp: float, ma_s: float, filtro_al_mm: float):
    E = np.linspace(10, kvp, 300)
    bremss = np.clip(kvp - E, 0, None)  # Kramers: I(E) ∝ Z (Emax − E)
    lineas = []
    if kvp > 69.5:  # energía de enlace K del tungsteno
        for e, peso in ((59.3, 1.0), (57.98, 0.58), (67.2, 0.33)):
            lineas.append((e, peso))
    espectro_ = bremss.copy()
    for e, peso in lineas:
        espectro_ += peso * 0.35 * kvp * np.exp(-0.5 * ((E - e) / 0.45) ** 2) * (1 - 69.5 / kvp) * 2.5
    # Filtración inherente (~2.5 mm Al) + adicional
    t = (2.5 + filtro_al_mm) / 10.0  # cm
    atten = np.exp(-np.array([mu("aluminio", e) for e in E]) * t)
    espectro_ = espectro_ * atten * ma_s
    return E, espectro_


def sim_espectro():
    return _card("2 · Espectro del tubo de Rayos X", [
        _grid([
            html.Div([
                _formula(r"$$I(E)\propto i\,Z\,(E_{\max}-E)\quad(\text{Kramers})\qquad E_{\max}=e\cdot\text{kVp}$$"),
                _formula(r"$$\text{Intensidad total}\;\propto\; \text{mAs}\cdot \text{kVp}^2 \cdot Z$$"),
                _md("- **kVp** define la energía **máxima** y desplaza el espectro (calidad del haz).\n"
                    "- **mAs** escala la **cantidad** de fotones (no cambia la forma).\n"
                    "- La **filtración** de Al elimina fotones de baja energía que solo darían dosis → el haz se "
                    "«endurece» y su energía media sube.\n"
                    "- Sobre **69.5 kVp** aparecen las **líneas características K** del tungsteno (Kα ≈ 59 keV, "
                    "Kβ ≈ 67 keV)."),
                html.Div("kVp", className="xrv-etiqueta"),
                dcc.Slider(id="lab-es-kvp", min=40, max=150, step=5, value=80,
                           marks={40: "40", 70: "70", 100: "100", 150: "150"},
                           tooltip={"placement": "bottom", "always_visible": True}),
                html.Div("mAs", className="xrv-etiqueta"),
                dcc.Slider(id="lab-es-mas", min=1, max=50, step=1, value=10, marks={1: "1", 25: "25", 50: "50"},
                           tooltip={"placement": "bottom", "always_visible": True}),
                html.Div("Filtración adicional (mm Al)", className="xrv-etiqueta"),
                dcc.Slider(id="lab-es-al", min=0, max=10, step=0.5, value=0, marks={0: "0", 5: "5", 10: "10"},
                           tooltip={"placement": "bottom", "always_visible": True}),
                dcc.Checklist(id="lab-es-ref", options=[{"label": " Mostrar espectro de referencia (80 kVp, 10 mAs)",
                                                         "value": "ref"}], value=["ref"],
                              className="xrv-checklist"),
            ]),
            html.Div([dcc.Graph(id="lab-es-fig", config={"displayModeBar": False}),
                      html.Div(id="lab-es-kpis", className="xrv-kpis")]),
        ], cols="minmax(0, 1fr) minmax(0, 1.3fr)"),
    ], "fa-solid fa-bolt")


# ============================================================
# 3 · INVERSO DEL CUADRADO
# ============================================================


def sim_distancia():
    return _card("3 · Ley del inverso del cuadrado y regla de compensación", [
        _grid([
            html.Div([
                _formula(r"$$\frac{I_1}{I_2}=\left(\frac{d_2}{d_1}\right)^2"
                         r"\qquad\qquad \frac{\text{mAs}_2}{\text{mAs}_1}=\left(\frac{d_2}{d_1}\right)^2$$"),
                _md("La radiación se reparte sobre un área que crece como $d^2$. Si alejas el tubo, para "
                    "mantener la misma exposición en el detector debes **aumentar los mAs** con el cuadrado de la "
                    "distancia (fórmula de mantenimiento de densidad)."),
                html.Div("Distancia inicial d₁ (cm)", className="xrv-etiqueta"),
                dcc.Slider(id="lab-d1", min=50, max=200, step=10, value=100, marks={50: "50", 100: "100", 180: "180"},
                           tooltip={"placement": "bottom", "always_visible": True}),
                html.Div("Nueva distancia d₂ (cm)", className="xrv-etiqueta"),
                dcc.Slider(id="lab-d2", min=50, max=200, step=10, value=180, marks={50: "50", 100: "100", 180: "180"},
                           tooltip={"placement": "bottom", "always_visible": True}),
                html.Div("mAs inicial", className="xrv-etiqueta"),
                dcc.Slider(id="lab-mas1", min=1, max=40, step=1, value=10, marks={1: "1", 20: "20", 40: "40"},
                           tooltip={"placement": "bottom", "always_visible": True}),
            ]),
            html.Div([dcc.Graph(id="lab-d-fig", config={"displayModeBar": False}),
                      html.Div(id="lab-d-kpis", className="xrv-kpis")]),
        ], cols="minmax(0, 1fr) minmax(0, 1.3fr)"),
    ], "fa-solid fa-ruler-horizontal")


# ============================================================
# 4 · CONTRASTE DEL SUJETO
# ============================================================


def sim_contraste():
    opciones = [{"label": v["nombre"], "value": k} for k, v in MATERIALES.items() if k not in ("plomo", "aluminio")]
    return _card("4 · Contraste del sujeto vs kVp", [
        _grid([
            html.Div([
                _formula(r"$$C=\frac{I_A-I_B}{I_A+I_B}=\tanh\!\Big(\tfrac{(\mu_B-\mu_A)\,x}{2}\Big)$$"),
                _md("Dos tejidos A y B del mismo espesor $x$ dejan pasar intensidades distintas. "
                    "Al **subir el kVp** los coeficientes $\\mu$ se parecen más (domina Compton, que casi no "
                    "depende de $Z$) → **menos contraste** (escala larga de grises). Por eso las mamografías "
                    "usan ~28 kVp y el tórax ~120 kVp (para ver pulmón y mediastino a la vez)."),
                html.Div("Tejido A", className="xrv-etiqueta"),
                dcc.Dropdown(id="lab-c-a", value="tejido", options=opciones, clearable=False, className="xrv-dropdown"),
                html.Div("Tejido B", className="xrv-etiqueta"),
                dcc.Dropdown(id="lab-c-b", value="hueso", options=opciones, clearable=False, className="xrv-dropdown"),
                html.Div("Espesor (cm)", className="xrv-etiqueta"),
                dcc.Slider(id="lab-c-x", min=0.5, max=10, step=0.5, value=2, marks={1: "1", 5: "5", 10: "10"},
                           tooltip={"placement": "bottom", "always_visible": True}),
                html.Div("kVp (energía efectiva ≈ 0.4·kVp)", className="xrv-etiqueta"),
                dcc.Slider(id="lab-c-kvp", min=50, max=150, step=5, value=70, marks={50: "50", 100: "100", 150: "150"},
                           tooltip={"placement": "bottom", "always_visible": True}),
            ]),
            html.Div([dcc.Graph(id="lab-c-fig", config={"displayModeBar": False}),
                      html.Div(id="lab-c-vista", className="xrv-img-fila")]),
        ], cols="minmax(0, 1fr) minmax(0, 1.3fr)"),
    ], "fa-solid fa-circle-half-stroke")


# ============================================================
# 5 · RUIDO CUÁNTICO
# ============================================================


def _fantoma(n=320):
    y, x = np.mgrid[0:n, 0:n] / n
    img = np.full((n, n), 0.05)                                              # aire
    img[((x - 0.5) / 0.42) ** 2 + ((y - 0.5) / 0.47) ** 2 < 1] = 0.75      # cuerpo
    img[((x - 0.33) / 0.13) ** 2 + ((y - 0.45) / 0.3) ** 2 < 1] = 0.35     # pulmón izq.
    img[((x - 0.67) / 0.13) ** 2 + ((y - 0.45) / 0.3) ** 2 < 1] = 0.35     # pulmón der.
    img[(np.abs(x - 0.5) < 0.035) & (y > 0.08) & (y < 0.95)] = 0.95         # columna
    img[((x - 0.55) / 0.11) ** 2 + ((y - 0.62) / 0.1) ** 2 < 1] = 0.82    # corazón
    for r, c in ((0.36, 0.33), (0.5, 0.7)):                                  # nódulos de bajo contraste
        img[((x - c) / 0.03) ** 2 + ((y - r) / 0.03) ** 2 < 1] = 0.42
    return img


def sim_ruido():
    return _card("5 · Ruido cuántico, SNR y CNR", [
        _grid([
            html.Div([
                _formula(r"$$N\sim\text{Poisson}(\bar N),\qquad \sigma=\sqrt{\bar N}$$"),
                _formula(r"$$\text{SNR}=\frac{\bar N}{\sqrt{\bar N}}=\sqrt{\bar N}$$"),
                _formula(r"$$\text{CNR}=\frac{|\bar S_A-\bar S_B|}{\sigma}\qquad\quad \bar N\propto\text{mAs}$$"),
                _md("Los fotones llegan al detector de forma **aleatoria** (Poisson). Con pocos fotones (bajo mAs) "
                    "la imagen es granulada (**moteado cuántico**). Para **duplicar el SNR** hay que "
                    "**cuadruplicar** los mAs… y la dosis. Es el compromiso calidad de imagen ↔ protección "
                    "radiológica (principio ALARA)."),
                html.Div("mAs (fotones por píxel ∝ mAs)", className="xrv-etiqueta"),
                dcc.Slider(id="lab-r-mas", min=0.5, max=50, step=0.5, value=4,
                           marks={0.5: "0.5", 10: "10", 25: "25", 50: "50"},
                           tooltip={"placement": "bottom", "always_visible": True}),
                html.Div("Suavizado posterior (σ del filtro gaussiano)", className="xrv-etiqueta"),
                dcc.Slider(id="lab-r-suav", min=0, max=3, step=0.25, value=0, marks={0: "0", 1: "1", 2: "2", 3: "3"},
                           tooltip={"placement": "bottom", "always_visible": True}),
            ]),
            html.Div([html.Div(id="lab-r-vista", className="xrv-img-fila"),
                      html.Div(id="lab-r-kpis", className="xrv-kpis")]),
        ], cols="minmax(0, 0.75fr) minmax(0, 1.6fr)"),
        _concepto("Conexión con el módulo de Procesamiento",
                  "El filtro gaussiano reduce $\\sigma$ (sube el SNR) pero también **borra los bordes** de los "
                  "nódulos pequeños. Mueve el suavizado y observa cómo los dos nódulos de bajo contraste "
                  "aparecen o desaparecen: ningún filtro crea información que los fotones no trajeron."),
    ], "fa-solid fa-braille")


# ============================================================
# 6 · DIGITALIZACIÓN
# ============================================================


def sim_digital():
    return _card("6 · Digitalización: profundidad de bits y muestreo", [
        _grid([
            html.Div([
                _formula(r"$$\text{Niveles de gris}=2^{b}\qquad "
                         r"q(x)=\Delta\left\lfloor\frac{x}{\Delta}+\tfrac12\right\rfloor,\;\;\Delta=\frac{x_{\max}}{2^b-1}$$"),
                _formula(r"$$f_{\text{Nyquist}}=\frac{1}{2\,\Delta x}\quad[\text{pl/mm}]$$"),
                _md("- **Bits** ($b$): cuántos tonos de gris distintos puede guardar cada píxel. Con pocos bits "
                    "aparecen **bandas** (posterización). Los detectores DR usan 12–16 bits.\n"
                    "- **Tamaño de píxel** ($\\Delta x$): la máxima frecuencia espacial que se puede representar "
                    "es la de Nyquist. Píxel más grande → menos resolución espacial."),
                html.Div("Profundidad de bits", className="xrv-etiqueta"),
                dcc.Slider(id="lab-dg-bits", min=1, max=12, step=1, value=4,
                           marks={1: "1", 4: "4", 8: "8", 12: "12"},
                           tooltip={"placement": "bottom", "always_visible": True}),
                html.Div("Tamaño de píxel (mm)", className="xrv-etiqueta"),
                dcc.Slider(id="lab-dg-px", min=0.1, max=1.0, step=0.05, value=0.2,
                           marks={0.1: "0.1", 0.5: "0.5", 1.0: "1.0"},
                           tooltip={"placement": "bottom", "always_visible": True}),
            ]),
            html.Div([html.Div(id="lab-dg-vista", className="xrv-img-fila"),
                      html.Div(id="lab-dg-kpis", className="xrv-kpis")]),
        ], cols="minmax(0, 1fr) minmax(0, 1.3fr)"),
        _concepto("Conexión con el paper TorchXRayVision",
                  "El paper normaliza usando $x_{\\max}=2^b-1$ (rango posible según los bits) y no el mín/máx de "
                  "cada imagen. Ahora entiendes por qué los bits importan: definen la escala de la señal."),
    ], "fa-solid fa-microchip")


# ============================================================
# LAYOUT
# ============================================================


def mostrar_laboratorio():
    return html.Div(
        [
            html.Div(
                [
                    html.Div(
                        [
                            html.Div("LABORATORIO · FÍSICA DE LA IMAGEN", className="xrv-hero-etiqueta"),
                            html.H1(["Laboratorio interactivo de ", html.Span("Rayos X")], className="xrv-hero-titulo"),
                            html.P("Mueve los controles y observa cómo cada fórmula se convierte en imagen. Cada "
                                   "simulador conecta la física (producción, atenuación, detección) con lo que "
                                   "luego verás en Procesamiento, Análisis y en la IA del paper.",
                                   className="xrv-hero-sub"),
                        ],
                        style={"position": "relative", "zIndex": 2},
                    ),
                    html.I(className="fa-solid fa-flask xrv-hero-icono"),
                ],
                className="xrv-hero",
            ),
            dcc.Tabs(
                id="lab-tabs", value="at", className="teoria-tabs",
                children=[
                    dcc.Tab(label=l, value=v, className="teoria-tab", selected_className="teoria-tab-selected",
                            children=html.Div(c, className="xrv-tab-contenido"))
                    for l, v, c in [
                        ("Atenuación", "at", sim_atenuacion()),
                        ("Espectro del tubo", "es", sim_espectro()),
                        ("Distancia", "d", sim_distancia()),
                        ("Contraste", "c", sim_contraste()),
                        ("Ruido y SNR", "r", sim_ruido()),
                        ("Digitalización", "dg", sim_digital()),
                    ]
                ],
            ),
        ],
        className="xrv-pagina",
    )


# ============================================================
# CALLBACKS
# ============================================================


def registrar_callbacks(app):

    @app.callback(Output("lab-at-fig", "figure"), Output("lab-at-tabla", "children"),
                  Input("lab-at-mat", "value"), Input("lab-at-E", "value"), Input("lab-at-x", "value"))
    def atenuacion(mats, E, x):
        mats = mats or ["tejido"]
        xs = np.linspace(0, 30, 300)
        fig = go.Figure()
        filas = []
        for m in mats:
            u = mu(m, E)
            fig.add_trace(go.Scatter(x=xs, y=100 * np.exp(-u * xs), name=MATERIALES[m]["nombre"],
                                     line=dict(color=MATERIALES[m]["color"], width=3)))
            filas.append(html.Tr([html.Td(MATERIALES[m]["nombre"]), html.Td(f"{u:.3f}"),
                                  html.Td(f"{np.log(2) / u:.2f}"), html.Td(f"{100 * np.exp(-u * x):.2f} %")]))
        fig.add_vline(x=x, line_dash="dash", line_color=ACENTO, annotation_text=f"x = {x} cm")
        fig.add_hline(y=50, line_dash="dot", line_color="#999", annotation_text="50 % (CHR)")
        fig.update_layout(title=f"Transmisión I/I₀ a {E} keV", xaxis_title="espesor (cm)", yaxis_title="I/I₀ (%)",
                          legend=dict(orientation="h", y=-0.25))
        tabla = html.Table(
            [html.Tr([html.Th("Material"), html.Th("μ (cm⁻¹)"), html.Th("CHR (cm)"), html.Th(f"I/I₀ a {x} cm")])]
            + filas, className="xrv-tabla")
        return _fig_base(fig, 360), tabla

    @app.callback(Output("lab-es-fig", "figure"), Output("lab-es-kpis", "children"),
                  Input("lab-es-kvp", "value"), Input("lab-es-mas", "value"), Input("lab-es-al", "value"),
                  Input("lab-es-ref", "value"))
    def espectro_cb(kvp, mas, al, ref):
        E, I = espectro(kvp, mas, al)
        fig = go.Figure()
        if ref:
            Er, Ir = espectro(80, 10, 0)
            fig.add_trace(go.Scatter(x=Er, y=Ir, name="Referencia 80 kVp · 10 mAs",
                                     line=dict(color="#aaa", dash="dot")))
        fig.add_trace(go.Scatter(x=E, y=I, name=f"{kvp} kVp · {mas} mAs · +{al} mm Al", fill="tozeroy",
                                 line=dict(color=VERDE, width=3), fillcolor="rgba(47,107,87,0.25)"))
        fig.update_layout(title="Espectro de emisión (unidades relativas)", xaxis_title="Energía (keV)",
                          yaxis_title="Nº de fotones", legend=dict(orientation="h", y=-0.25))
        fig.update_xaxes(range=[0, 155])
        e_media = float((E * I).sum() / max(I.sum(), 1e-9))
        total = float(np.trapezoid(I, E)) if hasattr(np, "trapezoid") else float(np.trapz(I, E))
        Er, Ir = espectro(80, 10, 0)
        total_ref = float(np.trapezoid(Ir, Er)) if hasattr(np, "trapezoid") else float(np.trapz(Ir, Er))
        kpis = [_kpi("Energía media", f"{e_media:.1f} keV", "≈ 1/3 – 1/2 del kVp", ACENTO),
                _kpi("Energía máxima", f"{kvp} keV", "= kVp"),
                _kpi("Cantidad relativa", f"{total / total_ref:.2f}×", "vs referencia", AZUL),
                _kpi("Líneas K del W", "Sí" if kvp > 69.5 else "No", "requiere > 69.5 kVp")]
        return _fig_base(fig, 360), kpis

    @app.callback(Output("lab-d-fig", "figure"), Output("lab-d-kpis", "children"),
                  Input("lab-d1", "value"), Input("lab-d2", "value"), Input("lab-mas1", "value"))
    def distancia(d1, d2, mas1):
        ds = np.linspace(40, 220, 200)
        fig = go.Figure(go.Scatter(x=ds, y=100 * (d1 / ds) ** 2, line=dict(color=VERDE, width=3),
                                   name="I relativa"))
        fig.add_trace(go.Scatter(x=[d1, d2], y=[100, 100 * (d1 / d2) ** 2], mode="markers+text",
                                 text=["d₁", "d₂"], textposition="top right",
                                 marker=dict(size=14, color=[VERDE, ACENTO]), showlegend=False))
        fig.update_layout(title="Intensidad relativa vs distancia", xaxis_title="distancia foco-detector (cm)",
                          yaxis_title="I (% de la inicial)")
        mas2 = mas1 * (d2 / d1) ** 2
        return _fig_base(fig, 340), [
            _kpi("Intensidad en d₂", f"{100 * (d1 / d2) ** 2:.0f} %", "sin compensar", ACENTO),
            _kpi("mAs necesarios en d₂", f"{mas2:.1f}", f"para igualar los {mas1} mAs a {d1} cm", AZUL),
            _kpi("Factor", f"×{(d2 / d1) ** 2:.2f}", "(d₂/d₁)²"),
        ]

    @app.callback(Output("lab-c-fig", "figure"), Output("lab-c-vista", "children"),
                  Input("lab-c-a", "value"), Input("lab-c-b", "value"), Input("lab-c-x", "value"),
                  Input("lab-c-kvp", "value"))
    def contraste(a, b, x, kvp):
        kvps = np.arange(40, 151, 5)
        C = [np.tanh((mu(b, 0.4 * k) - mu(a, 0.4 * k)) * x / 2) for k in kvps]
        c_act = float(np.tanh((mu(b, 0.4 * kvp) - mu(a, 0.4 * kvp)) * x / 2))
        fig = go.Figure(go.Scatter(x=kvps, y=np.abs(C), line=dict(color=VERDE, width=3), name="|C|"))
        fig.add_trace(go.Scatter(x=[kvp], y=[abs(c_act)], mode="markers", marker=dict(size=14, color=ACENTO),
                                 showlegend=False))
        fig.update_layout(title=f"Contraste {MATERIALES[a]['nombre']} vs {MATERIALES[b]['nombre']}",
                          xaxis_title="kVp", yaxis_title="|C|")
        fig.update_yaxes(range=[0, 1])
        # vista: dos bloques con la intensidad transmitida
        Ia = np.exp(-mu(a, 0.4 * kvp) * x)
        Ib = np.exp(-mu(b, 0.4 * kvp) * x)
        lienzo = np.zeros((120, 240))
        lienzo[:, :120] = Ia
        lienzo[:, 120:] = Ib
        img8 = (255 * (1 - lienzo / max(lienzo.max(), 1e-6) * 0.95)).astype(np.uint8)  # menos fotones = más blanco
        return _fig_base(fig, 320), [html.Div([
            html.Div(f"Así se vería en la placa  ·  C = {c_act:+.2f}", className="xrv-etiqueta"),
            html.Img(src=motor.a_data_uri(img8), className="xrv-img", style={"width": "100%", "maxWidth": "520px", "height": "auto", "imageRendering": "pixelated"}),
            html.Div(f"A: {MATERIALES[a]['nombre']}  |  B: {MATERIALES[b]['nombre']}", className="xrv-sub"),
        ], className="xrv-img-card")]

    _FANTOMA = _fantoma()

    @app.callback(Output("lab-r-vista", "children"), Output("lab-r-kpis", "children"),
                  Input("lab-r-mas", "value"), Input("lab-r-suav", "value"))
    def ruido(mas, suav):
        from scipy.ndimage import gaussian_filter
        rng = np.random.default_rng(1)
        N0 = 40.0 * mas                                    # fotones por píxel sin objeto
        trans = np.exp(-2.2 * _FANTOMA)                    # transmisión del fantoma
        Nbar = N0 * trans
        cuentas = rng.poisson(Nbar).astype(float)
        if suav > 0:
            cuentas = gaussian_filter(cuentas, suav)
        img = 1 - cuentas / max(N0 * trans.max(), 1e-6)    # pocos fotones = blanco
        img8 = np.clip(img * 255, 0, 255).astype(np.uint8)
        ideal8 = np.clip((1 - trans / trans.max()) * 255, 0, 255).astype(np.uint8)
        n = Nbar.shape[0]
        filas = slice(int(0.31 * n), int(0.62 * n))           # altura de los pulmones
        pulmon = (filas, slice(int(0.26 * n), int(0.39 * n)))  # pulmón izquierdo de la imagen
        medias = (filas, slice(int(0.49 * n), int(0.60 * n)))  # mediastino
        region = Nbar[pulmon]
        snr = float(np.sqrt(region.mean()))
        sig = float(cuentas[pulmon].std()) or 1.0
        cnr = float(abs(cuentas[pulmon].mean() - cuentas[medias].mean()) / sig)
        return [
            html.Div([html.Div("Imagen ideal (infinitos fotones)", className="xrv-etiqueta"),
                      html.Img(src=motor.a_data_uri(ideal8), className="xrv-img", style={"width": "100%", "maxWidth": "380px", "height": "auto"})],
                     className="xrv-img-card"),
            html.Div([html.Div(f"Imagen con {mas} mAs", className="xrv-etiqueta"),
                      html.Img(src=motor.a_data_uri(img8), className="xrv-img",
                               style={"width": "100%", "maxWidth": "380px", "height": "auto"})],
                     className="xrv-img-card"),
        ], [
            _kpi("Fotones/píxel (pulmón)", f"{region.mean():.0f}", "N̄"),
            _kpi("SNR = √N̄", f"{snr:.1f}", "mayor = menos ruido", ACENTO),
            _kpi("CNR pulmón/mediastino", f"{cnr:.1f}", "medido", AZUL),
            _kpi("Dosis relativa", f"{mas / 4:.1f}×", "vs 4 mAs"),
        ]

    _rx_ejemplo = {}

    @app.callback(Output("lab-dg-vista", "children"), Output("lab-dg-kpis", "children"),
                  Input("lab-dg-bits", "value"), Input("lab-dg-px", "value"))
    def digital(bits, px):
        if "img" not in _rx_ejemplo:
            try:
                lec = motor.leer_ejemplo("MPX1054_synpic37657.png")
                im = motor.recorte_central(lec["img"] / lec["maxval"])
                _rx_ejemplo["img"] = motor.redimensionar(im, 400)
            except Exception:
                _rx_ejemplo["img"] = np.tile(np.linspace(0, 1, 400), (400, 1))
        base = np.clip(_rx_ejemplo["img"], 0, 1)
        # muestreo: el tamaño de píxel de referencia es 0.1 mm → factor de submuestreo
        f = max(1, int(round(px / 0.1)))
        sub = base[::f, ::f]
        sub = np.kron(sub, np.ones((f, f)))[:400, :400]
        niveles = 2 ** bits
        q = np.round(sub * (niveles - 1)) / (niveles - 1)
        rampa = np.tile(np.linspace(0, 1, 400), (40, 1))
        rampa_q = np.round(rampa * (niveles - 1)) / (niveles - 1)
        return [
            html.Div([html.Div(f"Radiografía · {bits} bits · píxel {px:.2f} mm", className="xrv-etiqueta"),
                      html.Img(src=motor.a_data_uri((q * 255).astype(np.uint8)), className="xrv-img",
                               style={"width": "100%", "maxWidth": "440px", "height": "auto", "imageRendering": "pixelated"}),
                      html.Img(src=motor.a_data_uri((rampa_q * 255).astype(np.uint8)), className="xrv-img",
                               style={"maxHeight": "40px", "marginTop": "8px", "width": "100%"})],
                     className="xrv-img-card"),
        ], [
            _kpi("Niveles de gris", f"{niveles:,}", f"2^{bits}", ACENTO),
            _kpi("Frecuencia de Nyquist", f"{1 / (2 * px):.1f} pl/mm", "resolución máxima", AZUL),
            _kpi("Tamaño (43×43 cm)", f"{int(430 / px)}² px", "detector típico de tórax"),
            _kpi("Memoria", f"{(430 / px) ** 2 * bits / 8 / 1e6:.1f} MB", "sin compresión"),
        ]
