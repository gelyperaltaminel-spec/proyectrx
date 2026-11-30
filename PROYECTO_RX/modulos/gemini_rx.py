import os
import re
import hashlib
from pathlib import Path

from google import genai
from google.genai import types
from pypdf import PdfReader
from rank_bm25 import BM25Okapi
from dash import html, dcc

# ---------------------------------------------------------------------
# CONFIGURACION
# ---------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
RUTAS_DATASET = [
    BASE_DIR.parent / 'dataset_rx',
    Path.cwd() / 'dataset_rx',
    Path.cwd() / 'data' / 'dataset_rx',
    BASE_DIR / 'dataset_rx',
]
RUTAS_LIBROS = [
    BASE_DIR.parent / 'libros_rx',
    Path.cwd() / 'libros_rx',
    Path.cwd() / 'data' / 'libros_rx',
]
try:
    from dotenv import load_dotenv
    load_dotenv(BASE_DIR.parent / '.env')
except Exception:
    pass

# Modelo configurable desde .env (GEMINI_MODEL). Si falla, se prueban
# alternativas en orden hasta que una responda.
MODELO_GEMINI = os.getenv('GEMINI_MODEL', '')
MODELOS_RESPALDO = ['gemini-3.5-flash-lite', 'gemini-3.1-flash-lite', 'gemini-3.6-flash']
_modelos_detectados = None
CACHE_INDICE = BASE_DIR.parent / 'resultados' / 'indice_libros.pkl'
MAX_FRAGMENTOS = 6
MAX_CONTEXTO = 8500

SINONIMOS = {
    'dr': ['radiografia digital', 'detector digital', 'panel plano', 'flat panel detector'],
    'cr': ['radiografia computarizada', 'computed radiography', 'placa de fosforo'],
    'kv': ['kilovoltaje', 'tension del tubo', 'voltaje del tubo'],
    'ma': ['miliamperaje', 'corriente del tubo'],
    'tubo': ['tubo de rayos x', 'tubo radiogeno', 'ampolla'],
    'colimador': ['colimacion', 'limitador del haz'],
    'anodo': ['blanco del tubo', 'target'],
    'catodo': ['filamento', 'copa de enfoque'],
}
STOPWORDS = set('''que como cual cuales para por con sin una uno unos unas del las los el la
este esta esto son sobre explica explicame define dime quiero saber segun
libro libros pagina puedes es de y en al un me se su sus lo le mi
the of and a an in to is are for on with by as at from that this be or it its which
what how why does do'''.split())

_contexto_dataset = None
_libros_cache = None
_documentos = None
_corpus = None
_bm25 = None
_respuestas_cache = {}


def _buscar_directorio(rutas):
    for ruta in rutas:
        if ruta.exists() and ruta.is_dir():
            return ruta
    return None


def _limpiar(texto):
    texto = (texto or '').replace('\x00', ' ')
    texto = re.sub(r'[ \t]+', ' ', texto)
    texto = re.sub(r'\n{3,}', '\n\n', texto)
    return texto.strip()


def cargar_contexto_dataset():
    """Carga los TXT del dataset una sola vez."""
    global _contexto_dataset
    if _contexto_dataset is not None:
        return _contexto_dataset
    partes = []
    carpeta = _buscar_directorio(RUTAS_DATASET)
    if carpeta:
        for archivo in sorted(carpeta.glob('*.txt')):
            try:
                contenido = _limpiar(archivo.read_text(encoding='utf-8', errors='ignore'))
                if contenido:
                    partes.append(f'=== {archivo.name} ===\n{contenido}')
            except Exception as e:
                print(f'Error leyendo {archivo.name}: {e}')
    else:
        print('Aviso: No se encontro la carpeta dataset_rx.')
    _contexto_dataset = '\n\n'.join(partes)
    return _contexto_dataset


def cargar_libros():
    """Lee los PDF una sola vez y conserva el texto separado por pagina."""
    global _libros_cache
    if _libros_cache is not None:
        return _libros_cache
    _libros_cache = {}
    carpeta = _buscar_directorio(RUTAS_LIBROS)
    if not carpeta:
        print('Aviso: No se encontro la carpeta libros_rx.')
        return _libros_cache
    print('Primera carga de libros PDF...')
    for archivo in sorted(carpeta.glob('*.pdf')):
        try:
            reader = PdfReader(str(archivo))
            paginas = []
            for numero, pagina in enumerate(reader.pages, start=1):
                try:
                    texto = _limpiar(pagina.extract_text() or '')
                    if texto:
                        paginas.append((numero, texto))
                except Exception as e:
                    print(f'Error en {archivo.name}, pagina {numero}: {e}')
            _libros_cache[archivo.name] = paginas
            print(f'✅ {archivo.name}: {len(paginas)} paginas con texto.')
        except Exception as e:
            print(f'❌ Error leyendo {archivo.name}: {e}')
    return _libros_cache


def necesita_libros(pregunta):
    """Se conserva por compatibilidad con el modulo anterior."""
    return True


def _fragmentar(texto, limite=1100, solapamiento=160):
    texto = _limpiar(texto)
    if not texto:
        return []
    parrafos = [p.strip() for p in re.split(r'\n\s*\n', texto) if p.strip()]
    salida, actual = [], ''
    for parrafo in parrafos:
        if len(parrafo) > limite:
            if actual:
                salida.append(actual)
                actual = ''
            inicio = 0
            while inicio < len(parrafo):
                fin = min(inicio + limite, len(parrafo))
                salida.append(parrafo[inicio:fin])
                if fin == len(parrafo):
                    break
                inicio = fin - solapamiento
        elif len(actual) + len(parrafo) + 2 <= limite:
            actual = f'{actual}\n\n{parrafo}' if actual else parrafo
        else:
            if actual:
                salida.append(actual)
            actual = parrafo
    if actual:
        salida.append(actual)
    return salida


def _crear_documentos():
    docs = []
    carpeta = _buscar_directorio(RUTAS_DATASET)
    if carpeta:
        for archivo in sorted(carpeta.glob('*.txt')):
            try:
                texto = archivo.read_text(encoding='utf-8', errors='ignore')
                for i, frag in enumerate(_fragmentar(texto), start=1):
                    docs.append({'fuente': archivo.name, 'tipo': 'dataset',
                                 'ubicacion': f'fragmento {i}', 'texto': frag})
            except Exception as e:
                print(f'Error indexando {archivo.name}: {e}')
    for nombre, paginas in cargar_libros().items():
        for pagina, texto in paginas:
            for i, frag in enumerate(_fragmentar(texto), start=1):
                docs.append({'fuente': nombre, 'tipo': 'libro',
                             'ubicacion': f'pagina {pagina}, fragmento {i}', 'texto': frag})
    return docs


def _tokens(texto):
    return re.findall(r'[a-záéíóúñü0-9]+', (texto or '').lower())


def _expandir_consulta(pregunta):
    texto = (pregunta or '').lower()
    terminos = set(_tokens(texto))
    for sigla, equivalentes in SINONIMOS.items():
        if re.search(rf'(?<!\w){re.escape(sigla)}(?!\w)', texto):
            for equivalente in equivalentes:
                terminos.update(_tokens(equivalente))
    for sigla, equivalentes in SINONIMOS.items():
        if any(eq in texto for eq in equivalentes):
            terminos.add(sigla)
    return [t for t in terminos if t not in STOPWORDS and len(t) > 1]


def _firma_fuentes():
    """Firma (nombre, tamaño, fecha) de los TXT/PDF para invalidar la caché."""
    firma = []
    for rutas, patron in ((RUTAS_DATASET, '*.txt'), (RUTAS_LIBROS, '*.pdf')):
        carpeta = _buscar_directorio(rutas)
        if carpeta:
            for a in sorted(carpeta.glob(patron)):
                st = a.stat()
                firma.append((a.name, st.st_size, int(st.st_mtime)))
    return firma


def _cargar_documentos_cache():
    """Evita volver a leer los PDF (lento) en cada arranque."""
    try:
        import pickle
        if CACHE_INDICE.exists():
            with open(CACHE_INDICE, 'rb') as f:
                datos = pickle.load(f)
            if datos.get('firma') == _firma_fuentes():
                print([html.I(className="fa-solid fa-bolt", style={"marginRight": "8px"}), f"Índice de libros cargado desde caché ({len(datos['docs'])} fragmentos)."])
                return datos['docs']
    except Exception as e:
        print(f'Caché de índice no disponible: {e}')
    return None


def _guardar_documentos_cache(docs):
    try:
        import pickle
        CACHE_INDICE.parent.mkdir(parents=True, exist_ok=True)
        with open(CACHE_INDICE, 'wb') as f:
            pickle.dump({'firma': _firma_fuentes(), 'docs': docs}, f)
    except Exception as e:
        print(f'No se pudo guardar la caché del índice: {e}')


def precargar_indice_en_segundo_plano():
    """Construye el índice BM25 al iniciar la app sin bloquear la interfaz."""
    import threading
    threading.Thread(target=construir_indice_local, daemon=True).start()


GLOSARIO_ES_EN = {
    'capa hemirreductora': 'half value layer hvl', 'hemirreductora': 'half value layer',
    'atenuacion': 'attenuation', 'atenuación': 'attenuation', 'dispersion': 'scatter scattering',
    'dispersión': 'scatter scattering', 'efecto compton': 'compton scattering effect',
    'fotoelectrico': 'photoelectric absorption', 'fotoeléctrico': 'photoelectric absorption',
    'rejilla': 'grid', 'contraste': 'contrast', 'densidad': 'density', 'ruido': 'noise quantum mottle',
    'resolucion': 'spatial resolution', 'resolución': 'spatial resolution', 'detector': 'detector',
    'kilovoltaje': 'kilovoltage kvp', 'miliamperaje': 'milliamperage mas', 'filtracion': 'filtration',
    'filtración': 'filtration', 'colimacion': 'collimation', 'colimación': 'collimation',
    'dosis': 'dose', 'proteccion': 'radiation protection', 'protección': 'radiation protection',
    'anodo': 'anode target', 'ánodo': 'anode target', 'catodo': 'cathode filament',
    'cátodo': 'cathode filament', 'bremsstrahlung': 'bremsstrahlung', 'frenado': 'bremsstrahlung',
    'caracteristica': 'characteristic radiation', 'característica': 'characteristic radiation',
    'magnificacion': 'magnification', 'magnificación': 'magnification', 'distorsion': 'distortion',
    'penumbra': 'penumbra focal spot blur', 'foco': 'focal spot', 'espectro': 'emission spectrum',
    'histograma': 'histogram', 'procesamiento': 'image processing', 'ecualizacion': 'equalization',
    'ventana': 'window level width', 'radiografia digital': 'digital radiography',
    'radiografía digital': 'digital radiography', 'computarizada': 'computed radiography',
    'panel plano': 'flat panel detector', 'torax': 'chest', 'tórax': 'chest', 'pulmon': 'lung',
    'pulmón': 'lung', 'hueso': 'bone', 'tejido blando': 'soft tissue', 'inverso del cuadrado': 'inverse square law',
    'distancia': 'distance sid', 'exposicion': 'exposure', 'exposición': 'exposure',
}
_traducciones_cache = {}


def traducir_consulta(pregunta: str) -> str:
    """
    Devuelve palabras clave técnicas en inglés para la pregunta.
    1º glosario local (instantáneo); 2º Gemini flash-lite (≈1 s).
    """
    texto = (pregunta or '').lower()
    if texto in _traducciones_cache:
        return _traducciones_cache[texto]
    terminos = [en for es, en in GLOSARIO_ES_EN.items() if es in texto]
    try:
        prompt = ('Translate this Spanish radiology question into 4-10 English technical search '
                  'keywords (as used in radiography textbooks like Bushong). Reply with keywords only, '
                  f'separated by spaces, no punctuation.\n\nQuestion: {pregunta}')
        respuesta = _llamar_gemini(prompt, 0.0, solo_rapidos=True) or ''
        terminos.append(re.sub(r'[^a-zA-Z0-9 ]', ' ', respuesta)[:200])
    except Exception as e:
        print(f'Traducción de consulta no disponible: {e}')
    resultado = ' '.join(terminos)
    _traducciones_cache[texto] = resultado
    print(f'🌐 Consulta en inglés: {resultado}')
    return resultado


def _detectar_modelos(client):
    """
    Google retira versiones de Gemini con frecuencia. En lugar de fijar un
    nombre, se consulta la lista de modelos disponibles para la clave y se
    eligen los 'gemini-X.Y-flash' más recientes (una sola vez por sesión).
    """
    global _modelos_detectados
    if _modelos_detectados is not None:
        return _modelos_detectados
    try:
        encontrados = []
        for m in client.models.list():
            nombre = m.name.split('/')[-1]
            acciones = getattr(m, 'supported_actions', None) or []
            coincide = re.fullmatch(r'gemini-(\d+(?:\.\d+)?)-flash(-lite)?', nombre)
            if coincide and 'generateContent' in acciones:
                # Se prioriza "flash-lite": responde en ~1 s, ideal para un
                # chat educativo. Los "flash" razonan más pero tardan ~40 s.
                es_lite = 1 if coincide.group(2) else 0
                encontrados.append((es_lite, float(coincide.group(1)), nombre))
        encontrados.sort(reverse=True)
        lites = [n for lite, _, n in encontrados if lite][:2]
        flashes = [n for lite, _, n in encontrados if not lite][:2]
        _modelos_detectados = lites + flashes
        if _modelos_detectados:
            print(f'🤖 Modelos Gemini disponibles: {_modelos_detectados}')
    except Exception as e:
        print(f'No se pudo listar modelos de Gemini: {e}')
        _modelos_detectados = []
    return _modelos_detectados


def _llamar_gemini(prompt, temperatura=0.3, solo_rapidos=False):
    """Llama a Gemini probando modelos de respaldo si el principal falla."""
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        raise RuntimeError('no se encontro GEMINI_API_KEY. Revisa tu archivo .env.')
    client = genai.Client(api_key=api_key, http_options=types.HttpOptions(timeout=60000))
    ultimo_error = None
    vistos = []
    candidatos = ([MODELO_GEMINI] if MODELO_GEMINI else []) + _detectar_modelos(client) + MODELOS_RESPALDO
    if solo_rapidos:
        candidatos = [m for m in candidatos if 'lite' in m] or candidatos
    for modelo in candidatos:
        if modelo in vistos:
            continue
        vistos.append(modelo)
        try:
            response = client.models.generate_content(
                model=modelo,
                contents=prompt,
                config=types.GenerateContentConfig(temperature=temperatura),
            )
            texto = getattr(response, 'text', None)
            if texto:
                return texto
        except Exception as e:
            ultimo_error = e
            mensaje = str(e)
            # Solo se prueba otro modelo si el problema es el modelo en sí
            if not any(c in mensaje for c in ('404', 'NOT_FOUND', 'not found', 'not supported', '503',
                                                'UNAVAILABLE', 'timed out', 'Timeout', 'timeout')):
                raise
    if ultimo_error:
        raise ultimo_error
    return ''


def generar_texto_libre(prompt: str) -> str:
    """Uso general (p. ej. explicar resultados del módulo del paper)."""
    cached = consultar_con_cache(prompt)
    if cached:
        return cached
    try:
        texto = _llamar_gemini(prompt, 0.4) or 'Gemini no devolvió texto.'
        guardar_en_cache(prompt, texto)
        return texto
    except Exception as e:
        error = str(e)
        if '429' in error or 'RESOURCE_EXHAUSTED' in error:
            return '**Aviso:** Límite de consultas alcanzado temporalmente. Espera unos segundos e intenta de nuevo.'
        return f'**Aviso:** No se pudo conectar con Gemini: {error}'


def construir_indice_local():
    """Construye el indice BM25 local una sola vez."""
    global _documentos, _corpus, _bm25
    if _bm25 is not None:
        return _bm25
    _documentos = _cargar_documentos_cache()
    if _documentos is None:
        _documentos = _crear_documentos()
        _guardar_documentos_cache(_documentos)
    if not _documentos:
        print('Aviso: No hay contenido indexable en dataset_rx ni libros_rx.')
        _corpus = []
        return None
    _corpus = [_tokens(doc['texto']) or ['vacio'] for doc in _documentos]
    _bm25 = BM25Okapi(_corpus)
    print(f'🔎 Indice local creado: {len(_documentos)} fragmentos.')
    return _bm25


def recuperar_fragmentos(pregunta, max_fragmentos=MAX_FRAGMENTOS, solo_libros=False):
    """Recupera fragmentos locales; no consulta Internet ni servicios externos."""
    indice = construir_indice_local()
    if indice is None:
        return []
    consulta = _expandir_consulta(pregunta)
    if not consulta:
        return []
    puntuaciones = indice.get_scores(consulta)
    terminos_consulta = set(consulta)
    resultados = []
    for i, score in enumerate(puntuaciones):
        doc = _documentos[i]
        if solo_libros and doc['tipo'] != 'libro':
            continue
        tokens_documento = set(_corpus[i])
        coincidencias = terminos_consulta.intersection(tokens_documento)
        if not coincidencias:
            continue
        # BM25 puede producir puntuaciones negativas para terminos frecuentes;
        # por eso no se descartan solo por tener score <= 0.
        cobertura = len(coincidencias) / max(1, len(terminos_consulta))
        puntuacion_final = float(score) + (len(coincidencias) * 0.15) + cobertura
        resultados.append((puntuacion_final, doc, len(coincidencias)))
    resultados.sort(key=lambda item: item[0], reverse=True)
    minimo = 2 if len(terminos_consulta) >= 3 else 1
    resultados = [item for item in resultados if item[2] >= minimo]
    return [doc for _, doc, _ in resultados[:max_fragmentos]]


def _formatear_contexto(resultados):
    bloques, usados = [], 0
    for doc in resultados:
        bloque = f"[Fuente: {doc['fuente']} | {doc['ubicacion']}]\n{doc['texto']}"
        if usados + len(bloque) > MAX_CONTEXTO:
            break
        bloques.append(bloque)
        usados += len(bloque)
    return '\n\n---\n\n'.join(bloques)


def buscar_en_libros(pregunta_usuario, max_fragmentos=5):
    """Busca unicamente dentro de los libros PDF."""
    return _formatear_contexto(
        recuperar_fragmentos(pregunta_usuario, max_fragmentos, solo_libros=True)
    )


def _clave_cache(pregunta):
    normalizada = ' '.join((pregunta or '').lower().strip().split())
    return hashlib.sha256(normalizada.encode('utf-8')).hexdigest()


def consultar_con_cache(prompt: str):
    return _respuestas_cache.get(_clave_cache(prompt))


def guardar_en_cache(prompt: str, respuesta: str):
    if len(_respuestas_cache) >= 150:
        _respuestas_cache.pop(next(iter(_respuestas_cache)))
    _respuestas_cache[_clave_cache(prompt)] = respuesta


def generar_respuesta_rapida(pregunta_usuario: str):
    pregunta = (pregunta_usuario or '').strip()
    if not pregunta:
        return 'Escribe una pregunta para poder ayudarte.'
    if not os.getenv('GEMINI_API_KEY'):
        return ('**Aviso:** **Falta la clave de Gemini.** No se encontró el archivo `.env` con '
                '`GEMINI_API_KEY` en la carpeta del proyecto (junto a `main.py`).\n\n'
                '1. Copia `.env.example` y renómbralo como `.env`.\n'
                '2. Escribe tu clave: `GEMINI_API_KEY=tu_clave`.\n'
                '3. Cierra y vuelve a ejecutar `python main.py`.')
    cached = consultar_con_cache(pregunta)
    if cached:
        print('⚡ Respuesta recuperada desde cache.')
        return cached
    try:
        # Primero se busca localmente. Sin fragmentos, Gemini no se consulta.
        # Los libros (Bushong, Fauber) están en INGLÉS: se traduce la consulta
        # a términos técnicos en inglés para que la búsqueda BM25 los encuentre.
        consulta = pregunta + ' ' + traducir_consulta(pregunta)
        resultados = recuperar_fragmentos(consulta, MAX_FRAGMENTOS)
        print(f'🔎 Fragmentos seleccionados: {len(resultados)}')
        contexto = _formatear_contexto(resultados) if resultados else ''
        if not contexto.strip():
            # Respaldo: sin fragmentos locales se responde con conocimiento
            # general, pero se avisa explícitamente al estudiante.
            prompt = f'''Eres un docente de Imagenologia y Rayos X. Responde en español,
de forma breve (maximo 180 palabras), clara y didactica, usando Markdown
(negritas y viñetas). Si incluyes formulas, escribelas en texto simple.
Si la pregunta no trata sobre radiologia, imagenologia, procesamiento de
imagenes o IA medica, indica amablemente que solo respondes esos temas.

PREGUNTA: {pregunta}'''
            respuesta = _llamar_gemini(prompt, 0.3)
            if not respuesta:
                return 'Gemini no devolvio texto. Intenta nuevamente.'
            respuesta = ('_No encontré este tema en los libros del curso; '
                         'respuesta basada en conocimiento general._\n\n' + respuesta)
            guardar_en_cache(pregunta, respuesta)
            return respuesta
        fuentes = sorted({doc['fuente'] for doc in resultados})
        prompt = f'''Eres un asistente academico especializado en Imagenologia y Rayos X.

REGLAS DE FUENTES:
1. Tu fuente PRINCIPAL son los fragmentos locales (libros del curso y dataset)
   incluidos abajo. Basa la respuesta en ellos siempre que sea posible.
2. Si los fragmentos son insuficientes, puedes COMPLEMENTAR con conocimiento
   general de radiologia, pero en un parrafo aparte que empiece con
   "**Complemento general:**", para que el estudiante sepa que no viene del libro.
3. No inventes referencias, paginas ni cifras atribuidas a los libros.

INSTRUCCIONES:
- Los fragmentos de los libros estan en ingles: traduce las ideas, pero
  responde SIEMPRE en español, de forma sencilla, directa y sin redundancias
  (maximo 200 palabras), con Markdown (negritas y viñetas).
- Si incluyes una formula, escribela en texto simple (ej.: I = I0 · e^(-μx)).

FRAGMENTOS LOCALES:
{contexto}

PREGUNTA DEL USUARIO:
{pregunta}
'''
        respuesta = _llamar_gemini(prompt, 0.2)
        if not respuesta:
            return 'Gemini no devolvio texto. Intenta nuevamente.'
        respuesta += '\n\n_Fuentes: ' + ', '.join(fuentes) + '_'
        guardar_en_cache(pregunta, respuesta)
        return respuesta
    except Exception as e:
        error = str(e)
        print(f'Error en generar_respuesta_rapida: {error}')
        if '429' in error or 'RESOURCE_EXHAUSTED' in error:
            return '**Aviso:** Limite de consultas alcanzado temporalmente. Espera unos segundos e intenta de nuevo.'
        if '503' in error or 'UNAVAILABLE' in error:
            return '**Aviso:** El servicio de IA tiene alta demanda. Intenta de nuevo en un momento.'
        if 'API_KEY_INVALID' in error or 'API key not valid' in error or 'PERMISSION_DENIED' in error:
            return '**Aviso:** La clave GEMINI_API_KEY del archivo `.env` no es válida o fue desactivada. Genera otra en aistudio.google.com/apikey.'
        if 'getaddrinfo' in error or 'ConnectError' in error or 'Connection' in error:
            return '**Aviso:** No hay conexión a Internet: el asistente necesita Internet para consultar Gemini.'
        return f'Error al conectar con Gemini: {error}'


def reconstruir_indice_local():
    """Ejecutar despues de agregar, quitar o modificar TXT/PDF."""
    global _contexto_dataset, _libros_cache, _documentos, _corpus, _bm25, _respuestas_cache
    _contexto_dataset = None
    _libros_cache = None
    _documentos = None
    _corpus = None
    _bm25 = None
    _respuestas_cache = {}
    construir_indice_local()
    return f"Indice reconstruido: {len(_documentos or [])} fragmentos."


def mostrar_gemini():
    """Componente visual Dash original conservado."""
    return html.Div([
        html.H3('Asistente Gemini RX'),
        dcc.Textarea(
            id='input-pregunta-gemini',
            placeholder='Escribe una pregunta sobre Rayos X, imagenologia o procesamiento...',
            style={'width': '100%', 'height': 90},
        ),
        html.Button('Consultar IA', id='btn-consultar-gemini', n_clicks=0),
        dcc.Store(id='historial-gemini', data=[]),
        html.Div(id='historial-visible-gemini',
                 style={'marginTop': '15px', 'whiteSpace': 'pre-wrap'}),
    ])
