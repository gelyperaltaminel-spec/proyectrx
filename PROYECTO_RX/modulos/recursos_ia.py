"""
Recursos de aprendizaje para el Asistente IA
============================================

    buscar_fotos(pregunta)        → fotos/esquemas REALES de Wikimedia Commons
                                    (archivo libre, con enlace a la fuente)
    enlaces_aprendizaje(pregunta) → Markdown con enlaces: sección de la
                                    plataforma, Radiopaedia, Wikipedia, YouTube
    videos_markdown(pregunta)     → búsquedas de video en YouTube

No se envía ningún dato personal: solo el término de búsqueda.
"""

from __future__ import annotations

import json
import re
import urllib.parse
import urllib.request

UA = {"User-Agent": "PlataformaEducativaRX/1.0 (proyecto educativo)"}

# Palabra clave → sección de la plataforma donde se explica
SECCIONES = [
    (("compton", "fotoeléctr", "fotoelectr", "atenuaci", "dispersi", "interacci", "contraste del sujeto",
      "detector", "rejilla", "radiografía digital", "radiografia digital"), "/formacion", "Formación de imagen"),
    (("tubo", "ánodo", "anodo", "cátodo", "catodo", "bremsstrahlung", "frenado", "kvp", "kilovolt", "mas",
      "filtraci", "colimaci", "producción", "produccion", "rayos x"), "/fundamentos", "Fundamentos de RX"),
    (("beer", "capa hemirreductora", "espectro", "inverso del cuadrado", "ruido", "snr", "nyquist"),
     "/laboratorio", "Laboratorio de física"),
    (("brillo", "gamma", "histograma", "ecualizaci", "clahe", "ghe", "gaussian", "mediana", "bilateral",
      "sobel", "filtro", "kernel"), "/teoria-procesamiento", "Teoría del procesamiento"),
    (("psnr", "ssim", "mse", "entropía", "entropia", "métrica", "metrica"), "/analisis", "Análisis"),
    (("torchxrayvision", "densenet", "grad-cam", "gradcam", "segmentaci", "inteligencia artificial", " ia ",
      "cardiotor"), "/paper", "IA · TorchXRayVision"),
]


def seccion_plataforma(pregunta: str):
    t = f" {(pregunta or '').lower()} "
    for claves, ruta, nombre in SECCIONES:
        if any(c in t for c in claves):
            return ruta, nombre
    return None


def _tema(pregunta: str) -> str:
    """Quita muletillas de la pregunta para usarla como término de búsqueda."""
    t = (pregunta or "").lower()
    t = re.sub(r"[¿?¡!.,;:]", " ", t)
    for m in ("muéstrame", "muestrame", "muestra", "enséñame", "ensename", "quiero ver", "fotos", "foto",
              "fotografías", "fotografias", "imágenes", "imagenes", "imagen", "videos", "video", "vídeos",
              "vídeo", "reales", "real", "de un", "de una", "de los", "de las", "sobre", "busca", "explica",
              "qué es", "que es", "cómo funciona", "como funciona", "por favor", "porfa", "links", "enlaces"):
        t = t.replace(m, " ")
    return " ".join(t.split()) or "rayos x"


def enlaces_aprendizaje(pregunta: str) -> str:
    tema = _tema(pregunta)
    q = urllib.parse.quote_plus(tema)
    # Línea en blanco antes de «---»: si no, Markdown convierte el texto previo en título
    lineas = ["", "", "---", "", "**Para aprender más:**", ""]
    sec = seccion_plataforma(pregunta)
    if sec:
        lineas.append(f"- En esta plataforma: [{sec[1]}]({sec[0]})")
    lineas += [
        f"- [Radiopaedia (casos y artículos)](https://radiopaedia.org/search?q={q})",
        f"- [Wikipedia en español](https://es.wikipedia.org/w/index.php?search={q})",
        f"- [Videos en YouTube](https://www.youtube.com/results?search_query={urllib.parse.quote_plus(tema + ' rayos x')})",
    ]
    return "\n".join(lineas)


def videos_markdown(pregunta: str) -> str:
    tema = _tema(pregunta)
    busquedas = [f"{tema} rayos X explicación", f"{tema} radiología clase", f"{tema} x-ray physics"]
    lineas = [f"**Videos para aprender sobre «{tema}»**", ""]
    for b in busquedas:
        lineas.append(f"- [{b}](https://www.youtube.com/results?search_query={urllib.parse.quote_plus(b)})")
    lineas.append("")
    lineas.append("_Se abren en YouTube con los resultados más relevantes. Te recomiendo canales de "
                  "física médica o radiología (por ejemplo, búsquedas en español e inglés)._")
    sec = seccion_plataforma(pregunta)
    if sec:
        lineas.append(f"\nTambién puedes repasarlo en la plataforma: [{sec[1]}]({sec[0]})")
    return "\n".join(lineas)


def buscar_fotos(pregunta: str, terminos_en: str = "", maximo: int = 4) -> list[dict]:
    """
    Busca imágenes reales (fotos, radiografías, esquemas) en Wikimedia Commons.
    `terminos_en`: palabras clave en inglés (mejoran mucho los resultados).
    """
    consultas = [c for c in (terminos_en.strip(), _tema(pregunta)) if c]
    fotos, vistos = [], set()
    for consulta in consultas:
        url = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&generator=search"
               "&gsrnamespace=6&gsrlimit=12&prop=imageinfo&iiprop=url|mime&iiurlwidth=480&gsrsearch="
               + urllib.parse.quote(consulta + " filetype:bitmap"))
        try:
            req = urllib.request.Request(url, headers=UA)
            datos = json.load(urllib.request.urlopen(req, timeout=10))
        except Exception as exc:
            print(f"Commons no disponible: {exc}")
            continue
        paginas = sorted((datos.get("query", {}).get("pages", {}) or {}).values(), key=lambda p: p.get("index", 0))
        for p in paginas:
            info = (p.get("imageinfo") or [{}])[0]
            if info.get("mime") not in ("image/jpeg", "image/png", "image/webp", "image/gif"):
                continue
            titulo = p.get("title", "").replace("File:", "").rsplit(".", 1)[0].replace("_", " ")
            if titulo.lower() in vistos:
                continue
            vistos.add(titulo.lower())
            fotos.append({"src": info.get("thumburl") or info.get("url"),
                          "pagina": info.get("descriptionurl", ""), "titulo": titulo[:70]})
            if len(fotos) >= maximo:
                return fotos
    return fotos
