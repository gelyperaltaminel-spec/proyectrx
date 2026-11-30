from pathlib import Path
import tkinter as tk
from tkinter import filedialog
import numpy as np
from PIL import Image
import torch
import torchvision
import torchxrayvision as xrv

PESOS_MODELO = "densenet121-res224-all"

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


def seleccionar_imagen_en_pc() -> Path:
    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    ruta_seleccionada = filedialog.askopenfilename(
        title="Selecciona una radiografía de tórax (PNG o JPG de 8 bits)",
        filetypes=[
            ("Imágenes PNG / JPG", "*.png *.jpg *.jpeg"),
            ("Archivos PNG", "*.png"),
            ("Archivos JPG", "*.jpg *.jpeg"),
        ],
    )
    root.destroy()

    if not ruta_seleccionada:
        raise FileNotFoundError("No seleccionaste ningún archivo en la ventana.")

    return Path(ruta_seleccionada)


def preparar_imagen_8bit(ruta_imagen: Path) -> tuple[np.ndarray, torch.Tensor]:
    if not ruta_imagen.exists():
        raise FileNotFoundError(f"No existe el archivo: {ruta_imagen}")

    with Image.open(ruta_imagen) as img:
        if img.mode not in ("L", "RGB", "RGBA", "P"):
            raise ValueError(
                f"Modo '{img.mode}' no soportado en esta primera versión (usa PNG/JPG de 8 bits)."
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


def cargar_modelo(weights: str = PESOS_MODELO):
    modelo = xrv.models.DenseNet(weights=weights)
    modelo.eval()
    return modelo


def ejecutar_inferencia(ruta_imagen: Path):
    vista_224, tensor = preparar_imagen_8bit(ruta_imagen)
    modelo = cargar_modelo(PESOS_MODELO)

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
    return vista_224, tensor, resultados


if __name__ == "__main__":
    try:
        ruta_elegida = seleccionar_imagen_en_pc()
        print(f"Archivo elegido: {ruta_elegida}")
        vista, tensor, res = ejecutar_inferencia(ruta_elegida)
        print(
            f"Forma de entrada: {tuple(tensor.shape)} | "
            f"Rango: [{tensor.min():.1f}, {tensor.max():.1f}]"
        )
        print(f"Imagen preparada: {vista.shape}, dtype={vista.dtype}")
        print("\nPuntuaciones educativas (orden descendente, no son diagnóstico):")
        for item in res:
            print(f"- {item['patologia_es']} ({item['patologia_en']}): {item['puntaje']:.4f}")
    except Exception as exc:
        print(f"Aviso en prueba_ia.py: {exc}")