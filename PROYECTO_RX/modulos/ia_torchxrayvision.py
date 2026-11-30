import base64
import io
from pathlib import Path

from dash import Input, Output, State, dcc, html
import numpy as np
from PIL import Image, UnidentifiedImageError
import plotly.graph_objects as go
import torch
import torchvision
import torchxrayvision as xrv

PESOS_MODELO = "densenet121-res224-all"

PALETA_ACENTOS = ["#2ee6b5", "#a855f7", "#ec4899", "#f6ad7b", "#fde68a"]

ESTILO_TARJETA = {
    "backgroundColor": "#1f162e",
    "border": "1px solid #35264d",
    "borderRadius": "12px",
    "padding": "18px",
    "boxShadow": "0 8px 24px rgba(0, 0, 0, 0.28)",
}

ESTILO_TARJETA_IMAGEN = {
    **ESTILO_TARJETA,
    "display": "flex",
    "flexDirection": "column",
    "alignItems": "center",
    "textAlign": "center",
}

ESTILO_BOTON = {
    "padding": "10px 18px",
    "backgroundColor": "#2ee6b5",
    "color": "#120d1b",
    "fontWeight": "700",
    "border": "none",
    "borderRadius": "8px",
    "cursor": "pointer",
}

TRADUCCIONES_PATOLOGIAS = {
    "Atelectasis": "Atelectasia",
    "Consolidation": "Consolidación",
    "Infiltration": "Infiltración",
    "Pneumothorax": "Neumotórax",
    "Edema": "Edema",
    "Emphysema": "Enfisema",
    "Fibrosis": "Fibrosis",
    "Effusion": "Derrame pleural",
    "Pneumonia": "Neumonía",
    "Pleural_Thickening": "Engrosamiento pleural",
    "Cardiomegaly": "Cardiomegalia",
    "Nodule": "Nódulo",
    "Mass": "Masa",
    "Hernia": "Hernia",
    "Lung Lesion": "Lesión pulmonar",
    "Fracture": "Fractura",
    "Lung Opacity": "Opacidad pulmonar",
    "Enlarged Cardiomediastinum": "Cardiomediastino ensanchado",
}

_MODELO_CACHE = None


def _obtener_modelo():
    global _MODELO_CACHE
    if _MODELO_CACHE is None:
        modelo = xrv.models.DenseNet(weights=PESOS_MODELO)
        modelo.eval()
        _MODELO_CACHE = modelo
    return _MODELO_CACHE


def _preparar_imagen_pil(img: Image.Image) -> tuple[np.ndarray, torch.Tensor]:
    if img.mode not in ("L", "RGB", "RGBA", "P"):
        raise ValueError(
            f"Modo de imagen '{img.mode}' no soportado. Usa PNG o JPG de 8 bits."
        )
    if img.mode == "RGBA":
        img = img.convert("RGB")
    img_gris = img.convert("L")

    np_gris = np.array(img_gris, dtype=np.uint8)
    img_norm = xrv.datasets.normalize(np_gris, 255)

    transform = torchvision.transforms.Compose([
        xrv.datasets.XRayCenterCrop(),
        xrv.datasets.XRayResizer(224),
    ])
    img_proc = transform(img_norm[None, ...])
    tensor = torch.from_numpy(img_proc).unsqueeze(0).float()

    min_v, max_v = float(img_proc.min()), float(img_proc.max())
    if max_v > min_v:
        vista_224 = ((img_proc[0] - min_v) / (max_v - min_v) * 255.0).astype(np.uint8)
    else:
        vista_224 = np.zeros((224, 224), dtype=np.uint8)

    return vista_224, tensor


def _array_a_data_uri(arr: np.ndarray) -> str:
    pil_img = Image.fromarray(arr.astype(np.uint8), mode="L")
    buf = io.BytesIO()
    pil_img.save(buf, format="PNG")
    b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{b64}"


def _decodificar_upload(contents: str, filename: str | None) -> tuple[Image.Image, str]:
    if not contents or "," not in contents:
        raise ValueError("El archivo subido no tiene un formato válido.")

    nombre = filename or "imagen_subida"
    ext = Path(nombre).suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg"):
        raise ValueError(
            f"Formato '{ext or 'desconocido'}' no soportado. Selecciona un archivo PNG o JPG de 8 bits."
        )

    _, datos_b64 = contents.split(",", 1)
    try:
        raw_bytes = base64.b64decode(datos_b64, validate=True)
        with Image.open(io.BytesIO(raw_bytes)) as img:
            img.load()
            copia = img.copy()
    except (UnidentifiedImageError, OSError, ValueError) as exc:
        raise ValueError("No se pudo leer la imagen. Verifica que sea un PNG o JPG válido.") from exc

    return copia, nombre


def _inferir_desde_pil(img: Image.Image):
    vista_224, tensor = _preparar_imagen_pil(img)
    modelo = _obtener_modelo()

    with torch.no_grad():
        salida = modelo(tensor)[0].detach().cpu().numpy()

    resultados = []
    for patologia, puntaje in zip(modelo.pathologies, salida.tolist()):
        if not np.isnan(puntaje):
            resultados.append({
                "patologia_en": patologia,
                "patologia_es": TRADUCCIONES_PATOLOGIAS.get(patologia, patologia),
                "puntaje": float(puntaje),
            })

    resultados.sort(key=lambda item: item["puntaje"], reverse=True)
    return _array_a_data_uri(vista_224), resultados


def _construir_resumen_metricas(resultados: list[dict], nombre: str) -> html.Div:
    top_item = resultados[0] if resultados else None
    hallazgo_mayor = (
        f"{top_item['patologia_es']} ({top_item['puntaje']:.4f})"
        if top_item
        else "Sin datos"
    )

    def tarjeta_kpi(titulo, valor, color_valor):
        return html.Div(
            style={
                **ESTILO_TARJETA,
                "padding": "14px 16px",
            },
            children=[
                html.Div(
                    titulo,
                    style={
                        "fontSize": "0.78rem",
                        "letterSpacing": "0.06em",
                        "textTransform": "uppercase",
                        "color": "#b8b0c8",
                        "marginBottom": "6px",
                    },
                ),
                html.Div(
                    valor,
                    style={
                        "fontSize": "1.2rem",
                        "fontWeight": "700",
                        "color": color_valor,
                        "wordBreak": "break-word",
                    },
                ),
            ],
        )

    return html.Div(
        style={
            "display": "grid",
            "gridTemplateColumns": "repeat(auto-fit, minmax(220px, 1fr))",
            "gap": "14px",
            "marginBottom": "18px",
        },
        children=[
            tarjeta_kpi("Puntaje más alto (Top 1)", hallazgo_mayor, "#2ee6b5"),
            tarjeta_kpi("Hallazgos evaluados", str(len(resultados)), "#f6ad7b"),
            tarjeta_kpi("Entrada procesada", f"{nombre} · 224×224", "#d9468f"),
        ],
    )


def _construir_grafico(resultados: list[dict]) -> go.Figure:
    top = list(reversed(resultados[:12]))
    etiquetas = [f"{r['patologia_es']} ({r['patologia_en']})" for r in top]
    valores = [r["puntaje"] for r in top]
    colores = [PALETA_ACENTOS[i % len(PALETA_ACENTOS)] for i in range(len(top))]

    min_val = min(valores) if valores else 0.0
    max_val = max(valores) if valores else 1.0
    inferior = min(0.0, min_val * 1.1)
    superior = max_val + max(0.08, abs(max_val) * 0.16)

    fig = go.Figure(
        data=[
            go.Bar(
                x=valores,
                y=etiquetas,
                orientation="h",
                marker=dict(color=colores, line=dict(width=0)),
                text=[f"{v:.4f}" for v in valores],
                textposition="outside",
                textfont=dict(color="#f4f2f8", size=11),
                cliponaxis=False,
            )
        ]
    )
    fig.update_layout(
        title=dict(
            text="Puntuaciones educativas del modelo (orden descendente)",
            y=0.96,
            x=0.0,
            xanchor="left",
            font=dict(color="#f4f2f8", size=16),
        ),
        paper_bgcolor="#1f162e",
        plot_bgcolor="#171024",
        font=dict(color="#d8d2e6"),
        xaxis=dict(
            title="Puntuación de salida",
            range=[inferior, superior],
            gridcolor="#312447",
            zerolinecolor="#523d75",
        ),
        yaxis=dict(
            title="Hallazgo",
            gridcolor="#271c3a",
        ),
        height=470,
        margin=dict(l=235, r=75, t=82, b=48),
    )
    return fig


def _construir_tabla(resultados: list[dict]) -> html.Div:
    estilo_th = {
        "textAlign": "left",
        "padding": "10px 12px",
        "backgroundColor": "#2b1e40",
        "color": "#2ee6b5",
        "borderBottom": "1px solid #453166",
        "fontSize": "0.9rem",
    }
    filas = [
        html.Tr([
            html.Th("Hallazgo (Español)", style=estilo_th),
            html.Th("Patología (Inglés)", style=estilo_th),
            html.Th("Puntuación", style=estilo_th),
        ])
    ]
    for idx, r in enumerate(resultados):
        fondo_fila = "#1b1328" if idx % 2 == 0 else "#221833"
        estilo_td = {
            "padding": "9px 12px",
            "backgroundColor": fondo_fila,
            "color": "#f4f2f8",
            "borderBottom": "1px solid #2e2144",
            "fontSize": "0.9rem",
        }
        filas.append(
            html.Tr([
                html.Td(r["patologia_es"], style=estilo_td),
                html.Td(r["patologia_en"], style=estilo_td),
                html.Td(f"{r['puntaje']:.4f}", style={**estilo_td, "color": "#f6ad7b", "fontWeight": "600"}),
            ])
        )
    return html.Div(
        style={**ESTILO_TARJETA, "overflowX": "auto"},
        children=[
            html.H4(
                "Detalle de puntuaciones educativas",
                style={"color": "#f4f2f8", "marginTop": "0", "marginBottom": "10px"},
            ),
            html.Table(
                filas,
                style={"width": "100%", "borderCollapse": "collapse"},
            ),
        ],
    )


def mostrar_ia():
    return html.Div(
        id="ia-contenedor-principal",
        style={
            "backgroundColor": "#140e1f",
            "color": "#f4f2f8",
            "minHeight": "100vh",
            "padding": "24px 16px",
            "fontFamily": "system-ui, -apple-system, Segoe UI, Roboto, sans-serif",
        },
        children=[
            html.Div(
                style={"maxWidth": "1040px", "margin": "0 auto"},
                children=[
                    html.Div(
                        style={**ESTILO_TARJETA, "marginBottom": "18px"},
                        children=[
                            html.H2(
                                "Análisis Educativo de Radiografías de Tórax con TorchXRayVision",
                                style={"marginTop": "0", "marginBottom": "8px", "color": "#ffffff"},
                            ),
                            html.P(
                                "Demostración educativa basada en el artículo 'TorchXRayVision: A library of "
                                "chest X-ray datasets and models' (Cohen et al., Proceedings of Machine Learning "
                                "Research 172, 2022). Repositorio oficial: https://github.com/mlmed/torchxrayvision",
                                style={"margin": "0", "color": "#c7bfd9", "lineHeight": "1.5"},
                            ),
                        ],
                    ),
                    dcc.Store(id="ia-store-imagen"),
                    html.Div(
                        style={**ESTILO_TARJETA, "marginBottom": "18px"},
                        children=[
                            dcc.Upload(
                                id="ia-upload-imagen",
                                accept=".png,.jpg,.jpeg,image/png,image/jpeg",
                                multiple=False,
                                children=html.Div(
                                    style={
                                        "border": "2px dashed #6c4ea1",
                                        "borderRadius": "10px",
                                        "padding": "22px",
                                        "textAlign": "center",
                                        "backgroundColor": "#171024",
                                        "cursor": "pointer",
                                    },
                                    children=[
                                        html.Strong(
                                            "Arrastra o selecciona una radiografía (PNG o JPG de 8 bits)",
                                            style={"color": "#ffffff", "fontSize": "1rem"},
                                        ),
                                        html.Br(),
                                        html.Span(
                                            "Haz clic aquí para abrir el selector de archivos",
                                            style={
                                                "textDecoration": "underline",
                                                "color": "#2ee6b5",
                                                "fontWeight": "600",
                                            },
                                        ),
                                    ],
                                ),
                            ),
                            html.Div(
                                style={
                                    "display": "flex",
                                    "gap": "12px",
                                    "flexWrap": "wrap",
                                    "marginTop": "14px",
                                },
                                children=[
                                    html.Button(
                                        "Ejecutar inferencia",
                                        id="ia-btn-inferir",
                                        n_clicks=0,
                                        style=ESTILO_BOTON,
                                    ),
                                ],
                            ),
                        ],
                    ),
                    html.Div(
                        id="ia-mensaje-estado",
                        style={
                            "marginBottom": "18px",
                            "padding": "10px 14px",
                            "borderRadius": "8px",
                            "backgroundColor": "#231836",
                            "color": "#2ee6b5",
                            "fontWeight": "600",
                        },
                    ),
                    html.Div(
                        style={
                            "display": "grid",
                            "gridTemplateColumns": "repeat(auto-fit, minmax(320px, 1fr))",
                            "gap": "18px",
                            "marginBottom": "20px",
                        },
                        children=[
                            html.Div(
                                style=ESTILO_TARJETA_IMAGEN,
                                children=[
                                    html.H4(
                                        "Imagen cargada",
                                        style={"marginTop": "0", "marginBottom": "10px", "color": "#f6ad7b"},
                                    ),
                                    html.Div(
                                        id="ia-vista-cargada",
                                        style={
                                            "width": "100%",
                                            "display": "flex",
                                            "justifyContent": "center",
                                            "alignItems": "center",
                                        },
                                    ),
                                ],
                            ),
                            html.Div(
                                style=ESTILO_TARJETA_IMAGEN,
                                children=[
                                    html.H4(
                                        "Imagen preparada (escala de grises, recorte central, 224×224)",
                                        style={"marginTop": "0", "marginBottom": "10px", "color": "#d9468f"},
                                    ),
                                    html.Div(
                                        id="ia-vista-preparada",
                                        style={
                                            "width": "100%",
                                            "display": "flex",
                                            "justifyContent": "center",
                                            "alignItems": "center",
                                        },
                                    ),
                                ],
                            ),
                        ],
                    ),
                    html.Div(id="ia-resultados-contenedor"),
                    html.Div(
                        style={**ESTILO_TARJETA, "marginTop": "22px"},
                        children=[
                            html.H4(
                                "Alcance educativo y limitaciones",
                                style={"marginTop": "0", "color": "#2ee6b5"},
                            ),
                            html.Ul(
                                style={"marginBottom": "0", "color": "#d8d2e6", "lineHeight": "1.6"},
                                children=[
                                    html.Li(
                                        "Uso estrictamente educativo: las puntuaciones NO son un diagnóstico médico "
                                        "ni probabilidades clínicas que sumen 100 %."
                                    ),
                                    html.Li(
                                        "Los hallazgos pueden coexistir en una misma radiografía y el sistema no "
                                        "verifica automáticamente si la imagen corresponde a tórax."
                                    ),
                                    html.Li(
                                        "Modelo utilizado: DenseNet con pesos 'densenet121-res224-all'. La descarga "
                                        "inicial de pesos requiere internet; una vez guardados localmente pueden reutilizarse."
                                    ),
                                    html.Li(
                                        "Primera versión limitada a archivos PNG o JPG de 8 bits (no incluye DICOM ni "
                                        "16 bits en este módulo)."
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            )
        ],
    )


def registrar_callbacks(app):
    @app.callback(
        Output("ia-store-imagen", "data"),
        Output("ia-vista-cargada", "children"),
        Output("ia-mensaje-estado", "children"),
        Input("ia-upload-imagen", "contents"),
        State("ia-upload-imagen", "filename"),
        prevent_initial_call=True,
    )
    def manejar_subida(contents, filename):
        if not contents:
            return None, None, ""
        try:
            img, nombre = _decodificar_upload(contents, filename)
        except ValueError as exc:
            return None, None, f"Aviso: {exc}"

        vista_html = html.Div(
            style={
                "display": "flex",
                "flexDirection": "column",
                "alignItems": "center",
                "width": "100%",
            },
            children=[
                html.P(
                    f"Archivo: {nombre}",
                    style={"fontSize": "0.9em", "marginBottom": "10px", "color": "#c7bfd9"},
                ),
                html.Img(
                    src=contents,
                    style={
                        "width": "auto",
                        "maxWidth": "100%",
                        "height": "360px",
                        "objectFit": "contain",
                        "borderRadius": "10px",
                        "border": "1px solid #35264d",
                    },
                ),
            ],
        )
        return {"contents": contents, "filename": nombre}, vista_html, f"Imagen cargada: {nombre}"

    @app.callback(
        Output("ia-vista-preparada", "children"),
        Output("ia-resultados-contenedor", "children"),
        Output("ia-mensaje-estado", "children", allow_duplicate=True),
        Input("ia-btn-inferir", "n_clicks"),
        State("ia-store-imagen", "data"),
        prevent_initial_call=True,
    )
    def ejecutar_inferencia_ui(n_clicks, store_data):
        if not n_clicks:
            return None, None, ""
        if not store_data or not store_data.get("contents"):
            return (
                None,
                None,
                "Primero sube una radiografía PNG/JPG de 8 bits.",
            )
        try:
            img, nombre = _decodificar_upload(
                store_data["contents"], store_data.get("filename")
            )
            uri_224, resultados = _inferir_desde_pil(img)
        except Exception as exc:
            return None, None, f"Error durante la inferencia: {exc}"

        vista_prep = html.Img(
            src=uri_224,
            style={
                "width": "360px",
                "maxWidth": "100%",
                "height": "360px",
                "objectFit": "contain",
                "borderRadius": "10px",
                "border": "1px solid #35264d",
                "imageRendering": "pixelated",
            },
        )
        resultados_ui = html.Div([
            _construir_resumen_metricas(resultados, nombre),
            html.Div(
                style={**ESTILO_TARJETA, "marginBottom": "18px"},
                children=[dcc.Graph(figure=_construir_grafico(resultados))],
            ),
            _construir_tabla(resultados),
        ])
        return (
            vista_prep,
            resultados_ui,
            f"Inferencia completada para '{nombre}' (uso estrictamente educativo).",
        )