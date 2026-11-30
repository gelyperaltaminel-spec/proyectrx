"""
Motor de inferencia de TorchXRayVision
======================================

Implementación del paper:
    Cohen, J. P. et al. (2022). "TorchXRayVision: A library of chest X-ray
    datasets and models". Proceedings of Machine Learning Research 172
    (MIDL 2022). https://github.com/mlmed/torchxrayvision

Este módulo NO contiene componentes de Dash: solo la lógica.
La interfaz está en modulos/paper_torchxrayvision.py.

Qué se implementa del paper
---------------------------
§2.1  Clasificadores "core" (DenseNet-121 224 px y ResNet-50 512 px) con
      pesos entrenados en distintos datasets, intercambiables con 1 línea.
§2.2  Clasificador "baseline" de JF Healthcare (CheXpert).
§2.3  Interfaz común: model.pathologies alineado con la salida.
§2.4  Extracción de características (model.features) → vector latente.
§2.5  Autoencoder ResNetAE ("101-elastic"): encode → z → decode.
§3.1  Preprocesamiento común: escalar al rango [-1024, 1024] usando el
      rango POSIBLE de la imagen (bits), no su mín/máx; recorte central;
      redimensionado.
§1    Estudio de fallas: mapas de saliencia (gradiente y Grad-CAM),
      robustez frente a cambios de procesamiento y datos fuera de
      distribución.
Extra Segmentación anatómica (PSPNet de ChestX-Det, incluida en la
      librería) para medir el índice cardiotorácico.
"""

from __future__ import annotations

import base64
import io
import threading
from pathlib import Path

import numpy as np
from PIL import Image

# Las importaciones pesadas (torch, torchxrayvision) se hacen de forma
# perezosa para que la plataforma arranque rápido aunque torch tarde.
_torch = None
_xrv = None
_lock_import = threading.Lock()


def _libs():
    """Importa torch y torchxrayvision una sola vez."""
    global _torch, _xrv
    if _xrv is None:
        with _lock_import:
            if _xrv is None:
                import torch
                import torchxrayvision as xrv
                torch.set_grad_enabled(False)
                _torch, _xrv = torch, xrv
    return _torch, _xrv


def libreria_disponible() -> tuple[bool, str]:
    """Comprueba la instalación SIN importar torch (no bloquea la página)."""
    from importlib import metadata
    try:
        return True, (f"torchxrayvision {metadata.version('torchxrayvision')} · "
                      f"torch {metadata.version('torch').split('+')[0]}")
    except metadata.PackageNotFoundError as exc:  # pragma: no cover
        return False, f"Falta instalar {exc}: pip install torchxrayvision"


# ============================================================
# CATÁLOGO DE MODELOS (paper §2.1 y §2.2)
# ============================================================

MODELOS = {
    "densenet121-res224-all": {
        "nombre": "DenseNet-121 · ALL",
        "arquitectura": "DenseNet-121",
        "resolucion": 224,
        "datos": "NIH + CheXpert + MIMIC + PadChest + RSNA + Google + OpenI + SIIM + VinBrain",
        "descripcion": "Modelo 'core' entrenado con todos los datasets disponibles. "
                       "Es el más general y el recomendado por los autores como baseline.",
        "tipo": "core",
    },
    "densenet121-res224-nih": {
        "nombre": "DenseNet-121 · NIH",
        "arquitectura": "DenseNet-121",
        "resolucion": 224,
        "datos": "ChestX-ray8 (NIH, EE.UU.)",
        "descripcion": "Entrenado solo con NIH: sirve para estudiar cómo cambia la "
                       "predicción cuando el modelo vio un único hospital.",
        "tipo": "core",
    },
    "densenet121-res224-chex": {
        "nombre": "DenseNet-121 · CheXpert",
        "arquitectura": "DenseNet-121",
        "resolucion": 224,
        "datos": "CheXpert (Stanford, EE.UU.)",
        "descripcion": "Entrenado solo con CheXpert.",
        "tipo": "core",
    },
    "densenet121-res224-pc": {
        "nombre": "DenseNet-121 · PadChest",
        "arquitectura": "DenseNet-121",
        "resolucion": 224,
        "datos": "PadChest (Universidad de Alicante, España)",
        "descripcion": "Entrenado solo con PadChest (población europea).",
        "tipo": "core",
    },
    "densenet121-res224-mimic_ch": {
        "nombre": "DenseNet-121 · MIMIC (CheXpert labeler)",
        "arquitectura": "DenseNet-121",
        "resolucion": 224,
        "datos": "MIMIC-CXR (MIT, EE.UU.)",
        "descripcion": "Entrenado solo con MIMIC-CXR.",
        "tipo": "core",
    },
    "densenet121-res224-rsna": {
        "nombre": "DenseNet-121 · RSNA",
        "arquitectura": "DenseNet-121",
        "resolucion": 224,
        "datos": "RSNA Pneumonia Challenge",
        "descripcion": "Entrenado solo para neumonía / opacidad: la mayoría de "
                       "salidas serán NaN porque ese dataset no tiene esas etiquetas.",
        "tipo": "core",
    },
    "resnet50-res512-all": {
        "nombre": "ResNet-50 · 512 px · ALL",
        "arquitectura": "ResNet-50",
        "resolucion": 512,
        "datos": "Todos los datasets, a mayor resolución",
        "descripcion": "Otra arquitectura y más resolución: permite ver el efecto "
                       "de la arquitectura y del tamaño de entrada.",
        "tipo": "core",
    },
    "jfhealthcare": {
        "nombre": "JF Healthcare (baseline CheXpert)",
        "arquitectura": "DenseNet-121 (JF Healthcare)",
        "resolucion": 512,
        "datos": "CheXpert",
        "descripcion": "Modelo 'baseline' de otro grupo (Ye et al., 2020) adaptado a "
                       "la misma interfaz y escala de píxeles (paper §2.2).",
        "tipo": "baseline",
    },
}

MODELO_POR_DEFECTO = "densenet121-res224-all"

TRADUCCIONES = {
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

DESCRIPCION_PATOLOGIAS = {
    "Atelectasis": "Colapso parcial o total del pulmón; zona más radiopaca con pérdida de volumen.",
    "Consolidation": "El aire alveolar es reemplazado por líquido/células; opacidad homogénea.",
    "Infiltration": "Término de NIH para opacidades pulmonares mal definidas.",
    "Pneumothorax": "Aire en el espacio pleural; línea pleural visible sin trama pulmonar.",
    "Edema": "Líquido en el intersticio/alvéolos; patrón bilateral, en 'alas de mariposa'.",
    "Emphysema": "Destrucción alveolar; pulmones hiperinsuflados e hiperclaros.",
    "Fibrosis": "Cicatrización del tejido pulmonar; patrón reticular.",
    "Effusion": "Líquido en el espacio pleural; borra el ángulo costofrénico.",
    "Pneumonia": "Infección pulmonar; diagnóstico clínico-radiológico.",
    "Pleural_Thickening": "Engrosamiento de la pleura.",
    "Cardiomegaly": "Silueta cardiaca agrandada (índice cardiotorácico > 0.5 en PA).",
    "Nodule": "Opacidad redondeada < 3 cm.",
    "Mass": "Opacidad redondeada ≥ 3 cm.",
    "Hernia": "Hernia hiatal / diafragmática.",
    "Lung Lesion": "Lesión pulmonar focal (categoría general).",
    "Fracture": "Fractura (generalmente costal) visible en la placa.",
    "Lung Opacity": "Cualquier aumento de densidad del parénquima.",
    "Enlarged Cardiomediastinum": "Ensanchamiento del mediastino / silueta cardiaca.",
}


def traducir(p: str) -> str:
    return TRADUCCIONES.get(p, p)


# ============================================================
# CACHÉ DE MODELOS (se cargan una sola vez → inferencia rápida)
# ============================================================

_cache: dict = {}
_lock_modelos = threading.Lock()


def obtener_clasificador(clave: str):
    torch, xrv = _libs()
    with _lock_modelos:
        if clave not in _cache:
            if clave == "jfhealthcare":
                m = xrv.baseline_models.jfhealthcare.DenseNet()
            elif clave.startswith("resnet"):
                m = xrv.models.ResNet(weights=clave)
            else:
                m = xrv.models.DenseNet(weights=clave)
            m.eval()
            _cache[clave] = m
        return _cache[clave]


def obtener_autoencoder():
    torch, xrv = _libs()
    with _lock_modelos:
        if "ae" not in _cache:
            ae = xrv.autoencoders.ResNetAE(weights="101-elastic")
            ae.eval()
            _cache["ae"] = ae
        return _cache["ae"]


def obtener_segmentador():
    torch, xrv = _libs()
    with _lock_modelos:
        if "seg" not in _cache:
            seg = xrv.baseline_models.chestx_det.PSPNet()
            seg.eval()
            _cache["seg"] = seg
        return _cache["seg"]


def modelo_en_cache(clave: str) -> bool:
    return clave in _cache


def precargar_en_segundo_plano():
    """
    Importa torch en el hilo principal (importarlo desde varios hilos a la vez
    puede bloquearse en Windows) y luego descarga/carga el modelo por defecto
    en segundo plano.
    """
    try:
        _libs()
    except Exception as exc:
        print(f"⚠️ TorchXRayVision no disponible: {exc}")
        return

    def _tarea():
        try:
            obtener_clasificador(MODELO_POR_DEFECTO)
            print("✅ TorchXRayVision: modelo por defecto listo.")
        except Exception as exc:
            print(f"⚠️ TorchXRayVision no se pudo precargar: {exc}")

    threading.Thread(target=_tarea, daemon=True).start()


# ============================================================
# LECTURA DE IMÁGENES (PNG/JPG 8 o 16 bits y DICOM)
# ============================================================

CARPETA_EJEMPLOS = Path(__file__).resolve().parent.parent / "imagenes_rx" / "originales"

# Solo radiografías de tórax: el módulo rechaza otras regiones.
EJEMPLOS = {
    "MPX1054_synpic37657.png": "Tórax PA – ejemplo 1",
    "MPX1033_synpic45448.png": "Tórax PA – ejemplo 2",
    "MPX1031_synpic20032.png": "Tórax AP – ejemplo 3",
    "MPX1013_synpic34891.png": "Tórax con electrodos – ejemplo 4",
}


ETIQUETAS_CORTAS = {
    "MPX1013_synpic34891.png": "Tórax (electrodos)",
    "MPX1016_synpic34324.png": "Tórax lateral",
    "MPX1022_synpic17321.png": "Rodilla",
    "MPX1025_synpic35364.png": "Mano",
    "MPX1025_synpic35366.png": "Mano oblicua",
    "MPX1031_synpic20032.png": "Tórax AP",
    "MPX1033_synpic45448.png": "Tórax PA 2",
    "MPX1054_synpic37657.png": "Tórax PA 1",
    "MPX1066_synpic41929.png": "Abdomen",
    "MPX1066_synpic42034.png": "Abdomen 2",
    "MPX1082_synpic23180.png": "Pie",
    "MPX1082_synpic23181.png": "Pie oblicuo",
    "MPX1096_synpic19040.png": "Brazo",
    "MPX1098_synpic52480.png": "Mano 2",
    "MPX1113_synpic37662.png": "Pierna",
}


def listar_ejemplos() -> list[dict]:
    return [
        {"label": etiqueta, "value": nombre}
        for nombre, etiqueta in EJEMPLOS.items()
        if (CARPETA_EJEMPLOS / nombre).exists()
    ]


def _bits_desde_array(arr: np.ndarray) -> int:
    if arr.dtype == np.uint8:
        return 8
    if arr.dtype in (np.uint16, np.int16, np.int32, np.uint32):
        maximo = float(arr.max()) if arr.size else 0
        return 16 if maximo > 4095 else (12 if maximo > 255 else 8)
    return 8


def leer_bytes(raw: bytes, nombre: str = "imagen") -> dict:
    """
    Devuelve {"img": float32 2D, "maxval": rango posible, "bits": int,
    "formato": str, "nombre": str}.
    """
    ext = Path(nombre).suffix.lower()

    if ext in (".dcm", ".dicom") or raw[128:132] == b"DICM":
        import pydicom
        ds = pydicom.dcmread(io.BytesIO(raw))
        arr = ds.pixel_array.astype(np.float32)
        if arr.ndim == 3:
            arr = arr[..., 0] if arr.shape[-1] in (3, 4) else arr[0]
        bits = int(getattr(ds, "BitsStored", 16) or 16)
        if str(getattr(ds, "PhotometricInterpretation", "")).upper() == "MONOCHROME1":
            arr = (2 ** bits - 1) - arr
        arr = arr - min(0.0, float(arr.min()))
        return {"img": arr, "maxval": float(2 ** bits - 1), "bits": bits,
                "formato": "DICOM", "nombre": nombre}

    with Image.open(io.BytesIO(raw)) as im:
        im.load()
        if im.mode in ("I;16", "I;16B", "I;16L", "I"):
            arr = np.array(im).astype(np.float32)
            bits = 16
            maxval = 65535.0
        else:
            arr = np.array(im.convert("L")).astype(np.float32)
            bits = 8
            maxval = 255.0
    return {"img": arr, "maxval": maxval, "bits": bits,
            "formato": ext.replace(".", "").upper() or "PNG", "nombre": nombre}


def leer_contents(contents: str, nombre: str | None) -> dict:
    if not contents or "," not in contents:
        raise ValueError("El archivo subido no tiene un formato válido.")
    _, b64 = contents.split(",", 1)
    return leer_bytes(base64.b64decode(b64), nombre or "imagen_subida.png")


def leer_ejemplo(nombre: str) -> dict:
    ruta = CARPETA_EJEMPLOS / nombre
    return leer_bytes(ruta.read_bytes(), nombre)


# ============================================================
# PREPROCESAMIENTO (paper §3.1)
# ============================================================

def normalizar_xrv(img: np.ndarray, maxval: float) -> np.ndarray:
    """
    x' = (2·x / maxval − 1) · 1024   →   x' ∈ [-1024, 1024]

    Igual a xrv.datasets.normalize(img, maxval). Se usa el rango POSIBLE
    (2^bits − 1) y no el mín/máx de la imagen para no aumentar el
    contraste artificialmente (paper §3.1).
    """
    return (2.0 * (img.astype(np.float32) / float(maxval)) - 1.0) * 1024.0


def normalizar_minmax(img: np.ndarray) -> np.ndarray:
    """Alternativa NO usada por el paper (para comparar en la interfaz)."""
    mn, mx = float(img.min()), float(img.max())
    if mx <= mn:
        return np.zeros_like(img, dtype=np.float32)
    return (2.0 * (img - mn) / (mx - mn) - 1.0) * 1024.0


def recorte_central(img: np.ndarray) -> np.ndarray:
    """xrv.datasets.XRayCenterCrop: recorta el lado mayor para obtener un cuadrado."""
    h, w = img.shape[-2:]
    lado = min(h, w)
    y0 = h // 2 - lado // 2
    x0 = w // 2 - lado // 2
    return img[..., y0:y0 + lado, x0:x0 + lado]


def redimensionar(img: np.ndarray, size: int) -> np.ndarray:
    """xrv.datasets.XRayResizer: interpolación bilineal al tamaño del modelo."""
    from skimage.transform import resize
    return resize(img, (size, size), mode="constant", preserve_range=True,
                  anti_aliasing=False, order=1).astype(np.float32)


def preprocesar(lectura: dict, size: int = 224) -> dict:
    """Ejecuta la cadena de preprocesamiento completa y guarda cada paso."""
    norm = normalizar_xrv(lectura["img"], lectura["maxval"])
    crop = recorte_central(norm)
    final = redimensionar(crop, size)
    return {"normalizada": norm, "recortada": crop, "final": final, "size": size}


def a_tensor(img224: np.ndarray):
    torch, _ = _libs()
    return torch.from_numpy(img224[None, None, ...].astype(np.float32))


# ============================================================
# CLASIFICACIÓN (paper §2.1–§2.3)
# ============================================================

def clasificar(lectura: dict, clave: str = MODELO_POR_DEFECTO) -> list[dict]:
    """
    Devuelve una lista ordenada de {"en","es","p"} con p ∈ [0,1] o None (NaN).
    La salida de cada neurona pasa por una sigmoide independiente
    (clasificación multi-etiqueta): las probabilidades NO suman 1.
    """
    torch, _ = _libs()
    modelo = obtener_clasificador(clave)
    size = MODELOS.get(clave, {}).get("resolucion", 224)
    x = a_tensor(preprocesar(lectura, size)["final"])
    with torch.no_grad():
        salida = modelo(x)[0].cpu().numpy()
    res = []
    for pat, val in zip(modelo.pathologies, salida.tolist()):
        if not pat:
            continue
        res.append({
            "en": pat,
            "es": traducir(pat),
            "p": _valor(val),
        })
    res.sort(key=lambda r: -1 if r["p"] is None else r["p"], reverse=True)
    return res


def clasificar_array224(img224: np.ndarray, clave: str = MODELO_POR_DEFECTO) -> dict:
    """Clasifica una imagen YA normalizada a [-1024,1024] y de 224×224."""
    torch, _ = _libs()
    modelo = obtener_clasificador(clave)
    with torch.no_grad():
        salida = modelo(a_tensor(img224))[0].cpu().numpy()
    return {p: _valor(v) for p, v in zip(modelo.pathologies, salida.tolist()) if p}


def _valor(v: float):
    """
    NaN → None (etiqueta ausente en el dataset de entrenamiento).
    Algunos modelos (p. ej. ResNet-50 512) devuelven exactamente 0.5 para las
    patologías que no aprendieron (su umbral de calibración es NaN): también
    se tratan como «sin dato».
    """
    if v is None or np.isnan(v) or abs(v - 0.5) < 1e-7:
        return None
    return float(v)


# ============================================================
# EXPLICABILIDAD: GRADIENTE Y GRAD-CAM (estudio de fallas, paper §1)
# ============================================================

def _capa_objetivo(modelo):
    """Última capa convolucional (DenseNet: features.norm5; ResNet: layer4)."""
    if hasattr(modelo, "features") and hasattr(modelo.features, "norm5"):
        return modelo.features.norm5
    if hasattr(modelo, "model") and hasattr(modelo.model, "layer4"):
        return modelo.model.layer4
    raise ValueError("Arquitectura no soportada para Grad-CAM")


def saliencia(lectura: dict, patologia: str, clave: str = MODELO_POR_DEFECTO,
              metodo: str = "gradcam") -> dict:
    """
    Grad-CAM:   α_k = (1/Z) Σ_ij ∂y^c/∂A^k_ij ;  L = ReLU(Σ_k α_k A^k)
    Gradiente:  S = |∂y^c / ∂x|   (mapa de saliencia de Simonyan et al.)
    """
    torch, _ = _libs()
    modelo = obtener_clasificador(clave)
    size = MODELOS.get(clave, {}).get("resolucion", 224)
    img = preprocesar(lectura, size)["final"]
    idx = list(modelo.pathologies).index(patologia)

    with torch.enable_grad():
        x = a_tensor(img).requires_grad_(True)
        if metodo == "gradiente":
            y = modelo(x)[0, idx]
            y.backward()
            mapa = x.grad.detach().abs()[0, 0].numpy()
            from scipy.ndimage import gaussian_filter
            mapa = gaussian_filter(mapa, 2)
        else:
            capa = _capa_objetivo(modelo)
            act, grad = {}, {}

            def _hook(_m, _i, o):
                # Se clona la salida porque xrv aplica ReLU in-place después
                o = o.clone()
                act["a"] = o
                o.register_hook(lambda g: grad.__setitem__("g", g))
                return o

            h1 = capa.register_forward_hook(_hook)
            try:
                y = modelo(x)[0, idx]
                modelo.zero_grad()
                y.backward()
            finally:
                h1.remove()
            A = act["a"].detach()[0]
            G = grad["g"].detach()[0]
            pesos = G.mean(dim=(1, 2))
            cam = torch.relu((pesos[:, None, None] * A).sum(0)).numpy()
            from skimage.transform import resize
            mapa = resize(cam, (size, size), order=1)
        valor = float(y.detach())

    mapa = mapa - mapa.min()
    if mapa.max() > 0:
        mapa = mapa / mapa.max()
    return {"imagen": img, "mapa": mapa, "p": valor}


# ============================================================
# EXTRACCIÓN DE CARACTERÍSTICAS (paper §2.4)
# ============================================================

def caracteristicas(lectura: dict, clave: str = MODELO_POR_DEFECTO) -> np.ndarray:
    torch, _ = _libs()
    modelo = obtener_clasificador(clave)
    size = MODELOS.get(clave, {}).get("resolucion", 224)
    x = a_tensor(preprocesar(lectura, size)["final"])
    with torch.no_grad():
        # features2 = mapa de la última capa + ReLU + promedio global → vector
        # de 1024 valores (DenseNet). Si no existe, se promedia model.features.
        if hasattr(modelo, "features2"):
            f = modelo.features2(x)
        else:
            f = modelo.features(x)
            if f.ndim == 4:
                f = f.mean(dim=(2, 3))
    return f.reshape(-1).cpu().numpy()


def mapa_caracteristicas_ejemplos(clave: str = MODELO_POR_DEFECTO) -> dict:
    """Proyección PCA 2D de los vectores latentes de todas las imágenes de ejemplo."""
    nombres, vecs = [], []
    for nombre in sorted(p.name for p in CARPETA_EJEMPLOS.glob("*.png")):
        try:
            vecs.append(caracteristicas(leer_ejemplo(nombre), clave))
            nombres.append(nombre)
        except Exception:
            continue
    X = np.stack(vecs)
    Xc = X - X.mean(0)
    U, S, Vt = np.linalg.svd(Xc, full_matrices=False)
    coords = Xc @ Vt[:2].T
    var = (S ** 2) / max((S ** 2).sum(), 1e-9)
    return {"nombres": nombres, "coords": coords, "varianza": var[:2], "dim": X.shape[1]}


# ============================================================
# AUTOENCODER (paper §2.5)
# ============================================================

def autoencoder(lectura: dict) -> dict:
    torch, _ = _libs()
    ae = obtener_autoencoder()
    img = preprocesar(lectura, 224)["final"]
    with torch.no_grad():
        z = ae.encode(a_tensor(img))
        rec = ae.decode(z)[0, 0].cpu().numpy()
    z_np = z.cpu().numpy()
    err = img - rec
    mse = float(np.mean((img / 1024.0 - rec / 1024.0) ** 2))
    rango = 2.0  # [-1,1]
    psnr = float(10 * np.log10(rango ** 2 / mse)) if mse > 0 else float("inf")
    return {"original": img, "reconstruida": rec, "error": err, "z_shape": tuple(z_np.shape),
            "z": z_np, "mse": mse, "psnr": psnr}


# ============================================================
# SEGMENTACIÓN ANATÓMICA (PSPNet incluida en la librería)
# ============================================================

TRAD_ESTRUCTURAS = {
    "Left Clavicle": "Clavícula izquierda", "Right Clavicle": "Clavícula derecha",
    "Left Scapula": "Escápula izquierda", "Right Scapula": "Escápula derecha",
    "Left Lung": "Pulmón izquierdo", "Right Lung": "Pulmón derecho",
    "Left Hilus Pulmonis": "Hilio izquierdo", "Right Hilus Pulmonis": "Hilio derecho",
    "Heart": "Corazón", "Aorta": "Aorta", "Facies Diaphragmatica": "Cara diafragmática",
    "Mediastinum": "Mediastino", "Weasand": "Esófago", "Spine": "Columna",
}


def segmentar(lectura: dict) -> dict:
    torch, _ = _libs()
    seg = obtener_segmentador()
    img = preprocesar(lectura, 512)["final"]
    with torch.no_grad():
        out = seg(a_tensor(img))
    prob = 1 / (1 + np.exp(-out[0].cpu().numpy()))
    mascaras = prob > 0.5
    return {"imagen": img, "mascaras": mascaras, "estructuras": list(seg.targets)}


def verificar_torax(seg: dict) -> dict:
    """
    ¿Es una radiografía de tórax? Se usa la segmentación anatómica:
    en las placas de tórax los pulmones ocupan ~20–45 % de la imagen; en
    manos, pies, rodillas o abdomen, menos de 1 %.
      · es_torax  : pulmones ≥ 10 % de la imagen
      · frontal   : además se detecta el corazón (≥ 2 %); en una lateral no
    """
    est, m = seg["estructuras"], seg["mascaras"]
    pulmones = float(m[est.index("Left Lung")].mean() + m[est.index("Right Lung")].mean())
    corazon = float(m[est.index("Heart")].mean())
    return {"es_torax": pulmones >= 0.10, "frontal": corazon >= 0.02,
            "pulmones": pulmones, "corazon": corazon}


def indice_cardiotoracico(mascaras: np.ndarray, estructuras: list[str]) -> dict | None:
    """
    ICT = ancho máximo del corazón / ancho máximo del tórax (pulmones).
    Normal en proyección PA: ICT ≤ 0.50.
    """
    try:
        corazon = mascaras[estructuras.index("Heart")]
        pulmones = mascaras[estructuras.index("Left Lung")] | mascaras[estructuras.index("Right Lung")]
    except ValueError:
        return None

    def ancho(m):
        cols = np.where(m.any(0))[0]
        if cols.size == 0:
            return 0, None, None
        return int(cols.max() - cols.min()), int(cols.min()), int(cols.max())

    wc, c0, c1 = ancho(corazon)
    wt, t0, t1 = ancho(pulmones)
    if wt == 0 or wc == 0:
        return None
    filas_c = np.where(corazon.any(1))[0]
    filas_t = np.where(pulmones.any(1))[0]
    return {
        "ict": wc / wt, "ancho_corazon": wc, "ancho_torax": wt,
        "corazon_x": (c0, c1), "torax_x": (t0, t1),
        "y_corazon": int(np.median(filas_c)), "y_torax": int(np.percentile(filas_t, 75)),
        "area_pulmon_px": int(pulmones.sum()),
    }


# ============================================================
# DATASETS (paper §3) — metadatos reales incluidos en la librería
# ============================================================
# La librería pip trae las TABLAS DE ETIQUETAS (CSV) de varios datasets,
# pero NO las imágenes (cientos de GB que se descargan de cada fuente).
# Las clases xrv.datasets.* aceptan cualquier carpeta como imgpath: solo
# se lee la imagen al pedir dataset[i], así que con los CSV podemos usar
# .labels, .pathologies, .csv, totals(), views, unique_patients,
# relabel_dataset y MergeDataset exactamente como en el paper.

DATASETS_XRV = {
    "nih": ("ChestX-ray8 (NIH)", "NIH_Dataset", True),
    "chex": ("CheXpert (Stanford)", "CheX_Dataset", True),
    "pc": ("PadChest (España)", "PC_Dataset", True),
    "rsna": ("RSNA Pneumonia", "RSNA_Pneumonia_Dataset", True),
    "vin": ("VinDr-CXR (Vietnam)", "VinDr_Dataset", False),
    "siim": ("SIIM Pneumothorax", "SIIM_Pneumothorax_Dataset", False),
}

_cache_ds: dict = {}


def cargar_dataset(clave: str, views=("PA", "AP"), unique_patients=False):
    """Instancia la clase del dataset de la librería solo con sus metadatos."""
    import tempfile
    import warnings
    _, xrv = _libs()
    nombre, clase, usa_views = DATASETS_XRV[clave]
    k = (clave, tuple(sorted(views)), bool(unique_patients))
    if k not in _cache_ds:
        import inspect
        cls = getattr(xrv.datasets, clase)
        params = inspect.signature(cls.__init__).parameters
        kwargs = {"imgpath": tempfile.gettempdir()}
        if usa_views and "views" in params:
            kwargs["views"] = list(views)
        if "unique_patients" in params:
            kwargs["unique_patients"] = bool(unique_patients)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            _cache_ds[k] = cls(**kwargs)
    return _cache_ds[k]


def resumen_dataset(ds) -> dict:
    """Equivalente a dataset.totals(): positivos, negativos y sin dato por patología."""
    lab = np.asarray(ds.labels, dtype=float)
    res = {}
    for j, p in enumerate(ds.pathologies):
        col = lab[:, j]
        res[str(p)] = {"pos": int(np.nansum(col == 1)), "neg": int(np.nansum(col == 0)),
                       "nan": int(np.isnan(col).sum())}
    return res


def cobertura_default(claves, views=("PA", "AP")) -> dict:
    """
    relabel_dataset(default_pathologies, ds) para cada dataset → fracción
    de imágenes con etiqueta (no NaN) por patología. Explica los NaN de
    los modelos entrenados con un solo dataset.
    """
    import copy
    _, xrv = _libs()
    salida = {}
    for c in claves:
        ds = copy.copy(cargar_dataset(c, views))
        ds.labels = np.array(ds.labels, copy=True)
        xrv.datasets.relabel_dataset(xrv.datasets.default_pathologies, ds, silent=True)
        lab = np.asarray(ds.labels, dtype=float)
        salida[c] = {str(p): float((~np.isnan(lab[:, j])).mean()) for j, p in enumerate(ds.pathologies)}
    return salida


# ============================================================
# UTILIDADES DE IMAGEN
# ============================================================

def a_uint8(img: np.ndarray, rango: tuple | None = (-1024, 1024)) -> np.ndarray:
    if rango is None:
        mn, mx = float(img.min()), float(img.max())
    else:
        mn, mx = rango
    if mx <= mn:
        return np.zeros_like(img, dtype=np.uint8)
    return np.clip((img - mn) / (mx - mn) * 255.0, 0, 255).astype(np.uint8)


def a_data_uri(arr8: np.ndarray, fmt: str = "PNG") -> str:
    im = Image.fromarray(arr8)
    buf = io.BytesIO()
    im.save(buf, format=fmt)
    return f"data:image/{fmt.lower()};base64,{base64.b64encode(buf.getvalue()).decode()}"


def miniatura(lectura: dict, lado: int = 360) -> str:
    arr = a_uint8(lectura["img"], (0, lectura["maxval"]))
    im = Image.fromarray(arr)
    im.thumbnail((lado, lado))
    return a_data_uri(np.array(im))


def aplicar_procesamiento_xrv(lectura: dict, funcion) -> dict:
    """
    Aplica una función de procesamiento 8 bits (de modulos/procesamiento.py)
    y devuelve una nueva 'lectura' compatible con el motor.
    """
    arr8 = a_uint8(lectura["img"], (0, lectura["maxval"]))
    nuevo = funcion(arr8)
    return {**lectura, "img": nuevo.astype(np.float32), "maxval": 255.0, "bits": 8}
