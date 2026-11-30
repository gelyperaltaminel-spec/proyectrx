# Plataforma Educativa de Rayos X — versión integrada final

Aplicación web interactiva (Python + Dash + Plotly) para **aprender Rayos X**: desde la física
de la producción del haz hasta el procesamiento digital, el análisis cuantitativo y la
**inteligencia artificial aplicada a la radiografía de tórax**.

Esta versión **integra** el trabajo de todo el equipo y agrega la **implementación del paper**:

> Cohen, J. P., Viviano, J. D., Bertin, P., Morrison, P., Torabian, P., Guarrera, M., Lungren, M. P.,
> Chaudhari, A., Brooks, R., Hashir, M., & Bertrand, H. (2022). *TorchXRayVision: A library of chest
> X-ray datasets and models.* Proceedings of Machine Learning Research 172 (MIDL 2022).
> Código: https://github.com/mlmed/torchxrayvision

---

## 1. Recorrido de la plataforma

El menú sigue el orden **1 · Teoría → 2 · Aplicación → 3 · Implementación de paper**; cada página tiene
barra de progreso y botones «Anterior / Siguiente».

| Sección | Ruta | Contenido |
|---|---|---|
| Inicio | `/` | Portada, módulos, historia de los Rayos X |
| **1 · Teoría** | | |
| Fundamentos de RX | `/fundamentos` | Naturaleza, producción, tubo, parámetros, filtración, colimación y **Fórmulas clave** |
| Formación de imagen | `/formacion` | Atenuación, interacciones, dispersión, contraste, detectores, radiografía digital y **Fórmulas clave** |
| Laboratorio de física | `/laboratorio` | 6 simuladores: Beer-Lambert, espectro del tubo, inverso del cuadrado, contraste vs kVp, ruido cuántico/SNR/CNR, digitalización |
| Teoría del procesamiento | `/teoria-procesamiento` | **Nuevo.** Ecuaciones de todos los métodos (brillo, contraste, gamma, negativo, ventana W/L, GHE, CLAHE, convolución, Gaussiano, Mediana, Bilateral, Sobel) y de las métricas (μ, σ, MSE, PSNR, SSIM, entropía), cada una con demo interactiva, curva de transferencia, kernel visible y autoevaluación |
| **2 · Aplicación** | | |
| Procesamiento | `/procesamiento` | Aplicación de los métodos con **fichas «?»** |
| Análisis | `/analisis` | Estadísticas, histograma y métricas de calidad con fórmula |
| Actividades | `/actividades` | Actividades evaluadas |
| **3 · Paper** | | |
| IA · TorchXRayVision | `/paper` | Implementación del paper (ver sección 2) |
| Asistente IA | botón flotante | Gemini con búsqueda en los libros del curso (traduce la pregunta al inglés para buscar en Bushong/Fauber), Enter para enviar, sugerencias, imágenes y videos |

## 2. Implementación del paper (módulo `/paper`)

Se eligió una radiografía de ejemplo o se sube una propia (**PNG/JPG 8 o 16 bits y DICOM**) y se
recorren 8 pestañas:

| Pestaña | Qué se implementa | Sección del paper |
|---|---|---|
| ¿Cómo funciona? | Recorrido de una imagen (lectura → preprocesamiento → modelos → salidas), qué esperar con cada tipo de imagen y qué trae el GitHub | — |
| Datasets | Clases reales `xrv.datasets.*` (NIH, CheXpert, PadChest, RSNA, VinDr, SIIM) cargadas con las tablas de etiquetas que trae la librería: `totals()`, `views`, `unique_patients`, edad/sexo, `relabel_dataset` + cobertura de etiquetas | §3, §3.2, §3.3 |
| El paper | Problema, solución, 3 usos, arquitectura, Tabla 1 interactiva de datasets, constructor de nombres de pesos, entrenamiento (BCE, Adam, aumento de datos) con fórmulas, código | §1, §2.1, §3 |
| Preprocesamiento | Cadena común paso a paso: escala a [-1024, 1024] usando el rango posible (2ᵇ−1), recorte central, redimensionado bilineal; comparación con normalización mín/máx y su efecto en las predicciones | §3.1 |
| Clasificación | 8 modelos intercambiables (DenseNet-121 all/NIH/CheXpert/PadChest/MIMIC/RSNA, ResNet-50 512, JF Healthcare), umbral ajustable, mapa de calor de desacuerdo entre modelos, NaN explicados, explicación de resultados con Gemini | §2.1–2.3 |
| Explicabilidad | Grad-CAM y mapa de gradiente, con opacidad ajustable | §1 (estudio de fallas, saliencia) |
| Segmentación | PSPNet de 14 estructuras anatómicas + **índice cardiotorácico automático** | modelos incluidos en la librería |
| Autoencoder | ResNetAE «101-elastic»: código latente, reconstrucción, mapa de error, MSE y PSNR | §2.5 |
| Robustez y límites | Efecto de 10 transformaciones del módulo de Procesamiento sobre las predicciones (Δ y barrido), datos fuera de distribución, espacio de características (`model.features`) proyectado con PCA | §1, §2.4 |
| Autoevaluación | 10 preguntas con retroalimentación inmediata | — |

Archivos: `modulos/xrv_motor.py` (lógica de IA, sin interfaz) y `modulos/paper_torchxrayvision.py`
(interfaz y callbacks). Los modelos se descargan automáticamente la primera vez a
`~/.torchxrayvision` y quedan en caché en memoria: después cada inferencia tarda < 1 s.

> ⚠️ Uso exclusivamente educativo. Las salidas del modelo **no son un diagnóstico médico**.

## 3. Mejoras respecto a la versión anterior

- **Integración** de las mejoras de las dos compañeras (fichas «?» de Procesamiento; asistente
  Gemini con búsqueda BM25 en los libros, generación de imágenes con Cloudflare, detección de intención).
- **IA más eficiente**: el índice de los libros PDF se guarda en `resultados/indice_libros.pkl`
  (antes se releían los PDF en cada arranque) y se construye en segundo plano; el modelo de
  TorchXRayVision se precarga al iniciar; el modelo de Gemini se **detecta automáticamente**
  (Google retira versiones con frecuencia) y si un tema no está en los libros se responde con
  conocimiento general indicándolo; las respuestas se muestran con formato Markdown y con fuentes.
- **Justificación con fórmulas** en Fundamentos, Formación, Procesamiento, Análisis, Laboratorio y Paper.
- **Más interactividad**: 6 simuladores físicos, 8 pestañas de IA, cuestionario, ejemplos resueltos.

## 4. Instalación (Windows)

```powershell
python -m venv venv
venv\Scripts\activate
pip install torch torchvision --index-url https://download.pytorch.org/whl/cpu
pip install -r requirements.txt
copy .env.example .env      # y escribe tus claves en .env
python main.py
```

Abrir http://127.0.0.1:8050/

- Python 3.10 o superior (probado con 3.14).
- La primera ejecución descarga los pesos de los modelos (~30–200 MB cada uno) y construye el
  índice de los libros (1–2 min). Las siguientes son rápidas.
- `DASH_DEBUG=0` en `.env` desactiva el modo debug (arranque más rápido).

## 5. Estructura

```
PROYECTO_RX_INTEGRADO/
├── main.py
├── requirements.txt · .env.example · README.md
├── modulos/
│   ├── interfaz.py                 # menú, rutas, asistente flotante
│   ├── teoria_rx.py · formacion_imagen.py · formulas_rx.py
│   ├── procesamiento.py · contenido_procesamiento.py
│   ├── analisis.py · actividades.py
│   ├── laboratorio_fisica.py       # NUEVO: simuladores con fórmulas
│   ├── xrv_motor.py                # NUEVO: motor TorchXRayVision
│   ├── paper_torchxrayvision.py    # NUEVO: interfaz del paper
│   ├── ia_torchxrayvision.py       # primera versión (compañera 2), reemplazada por /paper
│   ├── gemini_rx.py · imagenes_rx.py · videos_rx.py · visuales_rx.py
├── assets/ (interfaz, teoria, formacion; paper.css nuevo)
├── dataset_rx/ · libros_rx/ · imagenes_rx/ · resultados/
└── pruebas/
```

## 6. Publicación web

El repositorio incluye `../render.yaml` y este directorio incluye un `Dockerfile` para publicar la plataforma completa en Render como una aplicación pública. En Render, crea un **Blueprint** desde este repositorio y confirma la configuración. El servicio necesita un plan con memoria suficiente para PyTorch; la configuración propone `Standard`, que puede tener costo. Revisa el precio mostrado por Render antes de crear el servicio.

La página queda accesible para cualquiera que tenga el enlace. Para habilitar el asistente Gemini y la generación de imágenes, configura `GEMINI_API_KEY`, `CLOUDFLARE_API_TOKEN` y `CLOUDFLARE_ACCOUNT_ID` como variables privadas en Render. Son opcionales: sin ellas, el resto de la plataforma sigue disponible. Render asigna la URL pública al terminar el despliegue.

La primera carga de los modelos TorchXRayVision puede tardar mientras se descargan los pesos. Las imágenes y resultados cargados por visitantes no deben contener información personal identificable.

## 7. Seguridad

El archivo `.env` contiene claves privadas: **no lo subas a un repositorio ni lo incluyas en el
entregable**. Usa `.env.example` como plantilla.
