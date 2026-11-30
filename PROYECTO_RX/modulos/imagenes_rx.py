import os
import base64
import json
import re
import urllib.request
import urllib.error

from dotenv import load_dotenv


# ============================================================
# CONFIGURACIÓN
# ============================================================

load_dotenv()

CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")
CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
CLOUDFLARE_MODEL = "@cf/black-forest-labs/flux-1-schnell"


# ============================================================
# PALABRAS RELACIONADAS CON RAYOS X
# ============================================================

PALABRAS_RX = [
    "rayos x",
    "rayos-x",
    "rayosx",
    "radiografía",
    "radiografia",
    "radiográfico",
    "radiografico",
    "radiología",
    "radiologia",
    "radiológico",
    "radiologico",
    "radiografía médica",
    "equipo de rayos x",
    "máquina de rayos x",
    "maquina de rayos x",
    "imagen médica",
    "imagen medica",
    "detector",
    "detectores",
    "cr",
    "dr",
    "ccd",
    "cmos",
    "tft",
    "tubo de rayos x",
    "tubo de rayos-x",
    "colimador",
    "generador de alta tensión",
    "generador de alta tension",
    "carcasa del tubo",
    "ánodo",
    "anodo",
    "cátodo",
    "catodo",
    "sala de radiología",
    "sala de radiologia",
]


# ============================================================
# COMPROBAR SI EL TEMA ES DE RAYOS X
# ============================================================

def es_tema_rx(texto):
    texto = texto.lower()

    # Palabras de varias palabras
    for palabra in PALABRAS_RX:
        if " " in palabra or "-" in palabra:
            if palabra in texto:
                return True

    # Palabras individuales
    palabras_individuales = [
        "radiografía",
        "radiografia",
        "radiología",
        "radiologia",
        "detector",
        "detectores",
        "ccd",
        "cmos",
        "tft",
        "colimador",
        "colimadores",
        "anodo",
        "ánodo",
        "catodo",
        "cátodo",
    ]

    for palabra in palabras_individuales:
        if re.search(r"\b" + re.escape(palabra) + r"\b", texto):
            return True

    # CR y DR necesitan comprobación especial porque son siglas
    if re.search(r"\bcr\b", texto):
        return True

    if re.search(r"\bdr\b", texto):
        return True

    return False


# ============================================================
# CONTEXTO DEL HISTORIAL
# ============================================================

def obtener_contexto(historial):
    if not historial:
        return ""

    ultimos = historial[-6:]

    contexto = []

    for mensaje in ultimos:
        if isinstance(mensaje, dict):
            pregunta = mensaje.get("pregunta", "")
            respuesta = mensaje.get("respuesta", "")

            if pregunta:
                contexto.append(f"Pregunta: {pregunta}")

            if respuesta:
                contexto.append(f"Respuesta: {respuesta}")

    return "\n".join(contexto)


# ============================================================
# DETECTAR TIPO DE IMAGEN
# ============================================================

def detectar_tipo_imagen(pregunta):
    """
    Detecta automáticamente qué tipo de imagen
    está solicitando el estudiante.
    """

    texto = pregunta.lower().strip()

    # --------------------------------------------------------
    # 1. RADIOGRAFÍA
    # --------------------------------------------------------

    palabras_radiografia = [
        "radiografía",
        "radiografia",
        "placa",
        "imagen radiográfica",
        "imagen radiografica",
        "radiografía de tórax",
        "radiografia de torax",
        "radiografía de pecho",
        "radiografia de pecho",
        "rayos x de tórax",
        "rayos x de torax",
    ]

    for palabra in palabras_radiografia:
        if palabra in texto:
            if "tórax" in texto or "torax" in texto or "pecho" in texto:
                return "radiografia_torax"

            return "radiografia"


    # --------------------------------------------------------
    # 2. EQUIPO DE RAYOS X
    # --------------------------------------------------------

    palabras_equipo = [
        "equipo de rayos x",
        "equipo de rayos-x",
        "máquina de rayos x",
        "maquina de rayos x",
        "máquina de rayos-x",
        "maquina de rayos-x",
        "aparato de rayos x",
        "aparato de rayos-x",
        "sistema de rayos x",
        "sistema radiográfico",
        "sistema radiografico",
        "equipo radiográfico",
        "equipo radiografico",
    ]

    for palabra in palabras_equipo:
        if palabra in texto:
            return "equipo_rayos_x"


    # --------------------------------------------------------
    # 3. TUBO DE RAYOS X
    # --------------------------------------------------------

    palabras_tubo = [
        "tubo de rayos x",
        "tubo de rayos-x",
        "tubo radiográfico",
        "tubo radiografico",
        "tubo de rayos",
    ]

    for palabra in palabras_tubo:
        if palabra in texto:
            return "tubo_rayos_x"


    # --------------------------------------------------------
    # 4. COMPONENTES ESPECÍFICOS DEL EQUIPO
    # --------------------------------------------------------

    if "colimador" in texto:
        return "colimador"

    if any(p in texto for p in [
        "generador de alta tensión", "generador de alta tension",
        "generador de rayos x", "generador de rayos-x",
        "high voltage generator", "generador de alto voltaje"
    ]):
        return "generador_alta_tension"

    if any(p in texto for p in ["carcasa del tubo", "housing del tubo", "tube housing"]):
        return "carcasa_tubo"

    if any(p in texto for p in ["cátodo", "catodo", "filamento", "copa de enfoque"]):
        return "catodo"

    if any(p in texto for p in ["ánodo", "anodo", "disco anódico", "disco anodico"]):
        return "anodo"

    # CR y DR deben comprobarse antes del detector genérico.
    if re.search(r"\bcr\b", texto) or "computed radiography" in texto or "radiografía computarizada" in texto or "radiografia computarizada" in texto:
        return "detector_cr"

    if re.search(r"\bdr\b", texto) or "digital radiography" in texto or "radiografía digital" in texto or "radiografia digital" in texto:
        return "detector_dr"

    # --------------------------------------------------------
    # 5. DETECTOR
    # --------------------------------------------------------

    palabras_detector = [
        "detector",
        "detectores",
        "detector de rayos x",
        "detector de rayos-x",
        "detector dr",
        "detector cr",
        "detector digital",
        "panel detector",
        "panel plano",
        "flat panel",
        "receptor de imagen",
    ]

    for palabra in palabras_detector:
        if palabra in texto:
            return "detector"


    # --------------------------------------------------------
    # 7. CONSOLA / PANEL DE CONTROL
    # --------------------------------------------------------

    palabras_consola = [
        "consola",
        "panel de control",
        "control de rayos x",
        "panel de mando",
        "estación de trabajo",
        "estacion de trabajo",
        "computadora de rayos x",
    ]

    for palabra in palabras_consola:
        if palabra in texto:
            return "consola"


    # --------------------------------------------------------
    # 8. SALA DE RADIOLOGÍA
    # --------------------------------------------------------

    palabras_sala = [
        "sala de radiología",
        "sala de radiologia",
        "sala radiográfica",
        "sala radiografica",
        "habitación de rayos x",
        "habitacion de rayos x",
        "cuarto de rayos x",
        "sala de rayos x",
    ]

    for palabra in palabras_sala:
        if palabra in texto:
            return "sala_radiologia"


    # --------------------------------------------------------
    # 9. PARTES DEL EQUIPO
    # --------------------------------------------------------

    palabras_partes = [
        "partes del equipo",
        "componentes del equipo",
        "partes de la máquina",
        "partes de la maquina",
        "componentes de rayos x",
        "componentes del sistema",
    ]

    for palabra in palabras_partes:
        if palabra in texto:
            return "partes_equipo"


    # --------------------------------------------------------
    # 10. IMAGEN GENERAL
    # --------------------------------------------------------

    return "general"


# ============================================================
# CREAR PROMPT SEGÚN EL TIPO
# ============================================================

def crear_prompt_imagen(pregunta, tipo, contexto=""):

    prompts = {

        # ----------------------------------------------------
        # EQUIPO COMPLETO
        # ----------------------------------------------------

        "equipo_rayos_x": """
Create a realistic high-quality photograph of a modern medical
X-ray radiography machine inside a hospital radiology room.

Show the COMPLETE X-ray equipment clearly, including:
- X-ray tube housing
- support arm
- radiographic table
- image detector
- structural components of the machine

The equipment must be clearly recognizable as a real medical
radiography system.

Professional medical photography.
Realistic materials and proportions.
Sharp focus.
High resolution.
Clean modern hospital environment.

DO NOT show an X-ray radiograph.
DO NOT show human anatomy.
DO NOT create a diagram.
DO NOT add labels.
DO NOT add text.
DO NOT add letters.
DO NOT add arrows.
DO NOT add captions.
DO NOT add symbols.
DO NOT add watermarks.
""",

        # ----------------------------------------------------
        # TUBO
        # ----------------------------------------------------

        "tubo_rayos_x": """
Create a photorealistic, technically accurate product photograph of a REAL
medical diagnostic X-ray tube assembly, not a futuristic scanner or lens.

Show a recognizable X-ray tube assembly in a three-quarter view. If shown
as a cutaway, clearly depict the evacuated glass/metal envelope, cathode
assembly with a tungsten filament and focusing cup, and the anode target
(discrete angled target on a rotating anode disc). Show the actual tube
insert and, where appropriate, its surrounding protective metal housing,
insulation and X-ray exit window. The cathode and anode must be opposite
ends of the tube insert, with believable engineering proportions and
physical connections.

The object must unmistakably resemble a real industrial medical X-ray
tube from a radiography system, as seen in a biomedical engineering
textbook or manufacturer product photograph. Neutral white studio
background, realistic metal and glass, accurate mechanical construction,
sharp focus, high detail.

STRICTLY AVOID: circular portal, camera lens, eye, speaker, turbine,
reactor, sci-fi device, glowing blue rings, fantasy machinery, abstract
orb, decorative symmetrical sculpture, or a generic circular scanner.
Do not substitute an image of a complete radiography room or a chest
radiograph for the tube itself.
DO NOT add labels, text, letters, arrows, diagram callouts or watermark.
""",

        "colimador": """
Create a photorealistic product photograph of a real diagnostic medical
X-ray beam collimator attached to the underside of an X-ray tube housing.
Show the rectangular metal collimator housing, adjustable lead shutters,
light-field window and control knobs or adjustment controls. Make the
beam-limiting device recognizable as radiographic equipment, with realistic
mechanical proportions and materials. Neutral studio background, sharp
focus, accurate biomedical engineering reference photography.

Do not depict a camera lens, circular portal, scanner ring or unrelated
optical device. No text, labels, arrows, diagram or watermark.
""",

        "generador_alta_tension": """
Create a photorealistic product photograph of a real high-voltage generator
used in a medical diagnostic X-ray system. Show a realistic industrial
metal electrical cabinet or generator assembly with insulated high-voltage
connections/cables, electrical terminals and cooling features. It should
look like genuine radiographic power-supply equipment, not a household
electrical box or science-fiction reactor. Neutral technical studio
background, accurate proportions, detailed realistic construction.
No text, labels, arrows, diagrams or watermark.
""",

        "carcasa_tubo": """
Create a photorealistic medical engineering product image of the protective
metal housing of a diagnostic X-ray tube assembly. Show the substantial
metal casing, mounting points, radiation-shielded enclosure and the X-ray
beam exit port/collimator interface. The housing must look like a real
radiography tube head, not a camera, loudspeaker or circular scanner.
Neutral background, realistic industrial materials and proportions.
No text, labels, arrows, diagrams or watermark.
""",

        "catodo": """
Create a technically accurate photorealistic macro product image of the
cathode assembly inside a diagnostic X-ray tube. Clearly show a small
coiled tungsten filament positioned within a shaped focusing cup, with
realistic refractory metal construction and scale. This is a physical
vacuum-tube component, not a light bulb or decorative glowing object.
Clean technical studio background, high-detail biomedical engineering
reference photography. No text, labels, arrows, diagrams or watermark.
""",

        "anodo": """
Create a technically accurate photorealistic product image of the anode
inside a diagnostic medical X-ray tube. Show a rotating anode disc with
its angled tungsten-rhenium target track and central rotor/stem structure.
Use realistic refractory metal appearance and believable engineering
proportions. Clearly depict an X-ray tube anode, not a turbine, fan,
propeller or decorative wheel. Neutral studio background, sharp focus.
No text, labels, arrows, diagrams or watermark.
""",

        # ----------------------------------------------------
        # DETECTOR GENERAL
        # ----------------------------------------------------

        "detector": """
Create a realistic high-quality medical photograph of a modern
digital X-ray detector.

Show a flat-panel X-ray detector used in diagnostic radiography.
The detector should be clearly visible as a real medical device,
with realistic dimensions, casing, surface and construction.

Professional medical equipment photography.
Sharp focus.
High detail.
Clean neutral background.

DO NOT add labels.
DO NOT add text.
DO NOT add letters.
DO NOT add arrows.
DO NOT create a diagram.
DO NOT add watermarks.
""",

        # ----------------------------------------------------
        # DETECTOR CR
        # ----------------------------------------------------

        "detector_cr": """
Create a realistic medical photograph of a Computed Radiography
(CR) imaging plate and CR reader used in X-ray imaging.

Clearly show the imaging plate and the CR reader as real medical
equipment used in a radiology department.

Professional medical equipment photography.
Sharp focus.
High detail.
Realistic materials.

DO NOT add labels.
DO NOT add text.
DO NOT add letters.
DO NOT add arrows.
DO NOT create a comparison table.
DO NOT create a diagram.
DO NOT add watermarks.
""",

        # ----------------------------------------------------
        # DETECTOR DR
        # ----------------------------------------------------

        "detector_dr": """
Create a realistic medical photograph of a Digital Radiography
(DR) flat-panel detector.

Show a modern flat-panel digital X-ray detector as a real medical
device used in a radiology department.

Professional medical equipment photography.
Sharp focus.
High detail.
Realistic proportions and materials.

DO NOT add labels.
DO NOT add text.
DO NOT add letters.
DO NOT add arrows.
DO NOT create a comparison table.
DO NOT create a diagram.
DO NOT add watermarks.
""",

        # ----------------------------------------------------
        # RADIOGRAFÍA GENERAL
        # ----------------------------------------------------

        "radiografia": """
Create a realistic diagnostic medical X-ray radiograph.

Show a genuine-looking radiographic image with realistic
X-ray grayscale appearance, anatomical structures and
medical imaging characteristics.

The result should look like a clinical radiographic image
used for university radiology education.

Sharp anatomical structures.
Good contrast.
High resolution.

DO NOT add explanatory text.
DO NOT add labels.
DO NOT add arrows.
DO NOT add diagrams.
DO NOT add random objects.
DO NOT add watermarks.
""",

        # ----------------------------------------------------
        # RADIOGRAFÍA DE TÓRAX
        # ----------------------------------------------------

        "radiografia_torax": """
Create a realistic diagnostic chest X-ray radiograph.

Show a frontal chest radiograph with realistic anatomical
structures including the lungs, ribs, heart and spine.

The image should look like a genuine clinical X-ray used
for university radiology education.

Realistic X-ray grayscale appearance.
Sharp anatomical structures.
Good contrast.
High resolution.

DO NOT add explanatory text.
DO NOT add labels.
DO NOT add arrows.
DO NOT add diagrams.
DO NOT add random objects.
DO NOT add watermarks.
""",

        # ----------------------------------------------------
        # CONSOLA
        # ----------------------------------------------------

        "consola": """
Create a realistic high-quality photograph of a medical X-ray
radiography control console.

Show a professional radiology workstation used to control
an X-ray examination.

Include realistic monitors, controls, keyboard and medical
equipment.

Professional hospital environment.
Sharp focus.
High detail.

DO NOT add readable text on screens.
DO NOT add labels.
DO NOT add arrows.
DO NOT create a diagram.
DO NOT add watermarks.
""",

        # ----------------------------------------------------
        # SALA
        # ----------------------------------------------------

        "sala_radiologia": """
Create a realistic photograph of a modern hospital X-ray
radiography room.

Clearly show the complete radiography equipment inside the room,
including the X-ray tube, support structure, radiographic table
and detector.

Professional clinical environment.
Realistic medical equipment.
Sharp focus.
High detail.
Clean hospital room.

DO NOT include patients.
DO NOT add labels.
DO NOT add text.
DO NOT add arrows.
DO NOT create a diagram.
DO NOT add watermarks.
""",

        # ----------------------------------------------------
        # PARTES
        # ----------------------------------------------------

        "partes_equipo": """
Create a realistic medical photograph showing the main physical
components of a diagnostic X-ray machine arranged clearly in a
professional radiology environment.

Show recognizable components such as:
- X-ray tube
- support arm
- radiographic table
- image detector
- control console

Use realistic medical equipment.

DO NOT add labels.
DO NOT add text.
DO NOT add arrows.
DO NOT create a technical diagram.
DO NOT add watermarks.
""",

        # ----------------------------------------------------
        # GENERAL
        # ----------------------------------------------------

        "general": """
Create a photorealistic, technically faithful image of the EXACT physical
medical X-ray component or imaging subject requested by the user.
Prioritize correct object identity, real-world geometry, materials,
mechanical construction and recognizable medical engineering details.
Do not replace the requested object with an abstract symbol or futuristic
science-fiction interpretation.

Use realistic medical equipment or authentic radiographic imaging
depending on the request.

Professional university radiology reference style.
Sharp focus.
High detail.
Clean composition.

DO NOT add labels.
DO NOT add text.
DO NOT add letters.
DO NOT add arrows.
DO NOT create tables.
DO NOT create comparison charts.
DO NOT create diagrams unless explicitly requested.
DO NOT add watermarks.
"""
    }

    prompt_base = prompts.get(tipo, prompts["general"])

    prompt_final = f"""
{prompt_base}

USER REQUEST:
{pregunta}
"""

    if contexto:
        prompt_final += f"""

PREVIOUS CONVERSATION CONTEXT:
{contexto}

Use the previous context only to understand what the student
is referring to. The current request has priority.
"""

    return prompt_final


# ============================================================
# GENERAR IMAGEN
# ============================================================

def generar_imagen_rx(pregunta, historial=None):
    """Genera una imagen educativa de Rayos X usando Cloudflare Workers AI."""

    if not CLOUDFLARE_API_TOKEN:
        return {"ok": False, "error": "No se encontró CLOUDFLARE_API_TOKEN en el archivo .env."}
    if not CLOUDFLARE_ACCOUNT_ID:
        return {"ok": False, "error": "No se encontró CLOUDFLARE_ACCOUNT_ID en el archivo .env."}
    if not es_tema_rx(pregunta):
        return {"ok": False, "error": "La generación está disponible únicamente para temas de Rayos X e Imagenología."}

    tipo = detectar_tipo_imagen(pregunta)
    contexto = obtener_contexto(historial)
    prompt = crear_prompt_imagen(pregunta, tipo, contexto)

    # Evitar que el historial desplace la descripción técnica del objeto.
    if len(prompt) > 1900:
        prompt = crear_prompt_imagen(pregunta, tipo, "")
    if len(prompt) > 2048:
        prompt = prompt[:2048]

    url = (
        "https://api.cloudflare.com/client/v4/accounts/"
        f"{CLOUDFLARE_ACCOUNT_ID}/ai/run/{CLOUDFLARE_MODEL}"
    )
    payload = {"prompt": prompt, "steps": 4}
    request = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {CLOUDFLARE_API_TOKEN}",
            "Content-Type": "application/json",
        },
        method="POST",
    )

    try:
        with urllib.request.urlopen(request, timeout=180) as response:
            result = json.loads(response.read().decode("utf-8"))

        if not result.get("success", False):
            errors = result.get("errors", [])
            detail = "; ".join(
                str(item.get("message", item)) if isinstance(item, dict) else str(item)
                for item in errors
            )
            return {"ok": False, "error": detail or "Cloudflare no pudo generar la imagen."}

        image_b64 = result.get("result", {}).get("image")
        if not image_b64:
            return {"ok": False, "error": "Cloudflare respondió, pero no devolvió la imagen."}

        # Comprobar que el contenido Base64 sea válido antes de enviarlo a Dash.
        base64.b64decode(image_b64, validate=True)
        return {
            "ok": True,
            "imagen": image_b64,
            "mime_type": "image/jpeg",
            "tipo": tipo,
        }

    except urllib.error.HTTPError as error:
        body = error.read().decode("utf-8", errors="replace")
        try:
            data = json.loads(body)
            errors = data.get("errors", [])
            detail = "; ".join(
                str(item.get("message", item)) if isinstance(item, dict) else str(item)
                for item in errors
            )
        except Exception:
            detail = body or str(error)

        messages = {
            401: "Cloudflare rechazó el token. Comprueba CLOUDFLARE_API_TOKEN.",
            403: "El token no tiene permisos suficientes para Workers AI.",
            402: "Cloudflare requiere créditos o habilitar facturación para este uso.",
            404: "No se encontró el modelo o la ruta. Comprueba el Account ID y el modelo.",
        }
        return {"ok": False, "error": f"{messages.get(error.code, f'Error HTTP {error.code} de Cloudflare.') } Detalle: {detail}"}

    except urllib.error.URLError as error:
        return {"ok": False, "error": f"No se pudo conectar con Cloudflare: {error.reason}"}
    except Exception as error:
        return {"ok": False, "error": f"Error al generar la imagen con Cloudflare: {error}"}

