"""
Fichas de fórmulas clave para los módulos de Teoría y Formación de imagen.

Cada ficha: título, fórmula (LaTeX/MathJax), variables y un ejemplo numérico
resuelto, con un enlace al simulador del Laboratorio cuando existe.
"""

from dash import dcc, html

from modulos.paper_torchxrayvision import _aviso, _card, _formula, _grid, _md


def _ficha(titulo, formula, variables, ejemplo, icono="fa-solid fa-square-root-variable", enlace=None):
    hijos = [_formula(formula), _md(variables)]
    if ejemplo:
        hijos.append(html.Details([html.Summary([html.I(className="fa-solid fa-calculator"),
                                                 html.Span("Ejemplo resuelto")]),
                                   html.Div(_md(ejemplo), className="xrv-detalle-body")], className="xrv-detalle"))
    if enlace:
        hijos.append(dcc.Link([html.I(className="fa-solid fa-flask", style={"marginRight": "6px"}),
                               "Probar en el laboratorio →"], href="/laboratorio", className="explorar-link"))
    return _card(titulo, hijos, icono)


def seccion_formulas_produccion():
    return html.Div([
        _md("Las fórmulas que gobiernan la **naturaleza** y la **producción** de los Rayos X. "
            "Despliega cada ejemplo para ver cómo se aplica con números reales."),
        _grid([
            _ficha("Energía del fotón",
                   r"$$E=h\nu=\frac{hc}{\lambda}\qquad E\,[\text{keV}]=\frac{1.24}{\lambda\,[\text{nm}]}$$",
                   "$h=6.626\\times10^{-34}$ J·s (Planck), $c=3\\times10^{8}$ m/s, $\\nu$ frecuencia, $\\lambda$ "
                   "longitud de onda. Mayor energía ↔ menor longitud de onda.",
                   "Un fotón de **0.0155 nm**: $E = 1.24/0.0155 \\approx$ **80 keV**.", "fa-solid fa-wave-square"),
            _ficha("Ley de Duane-Hunt (λ mínima)",
                   r"$$\lambda_{\min}\,[\text{nm}]=\frac{1.24}{\text{kVp}}$$",
                   "El electrón más rápido convierte **toda** su energía cinética $eV$ en un único fotón: es el "
                   "fotón más energético del espectro.",
                   "A **100 kVp**: $\\lambda_{\\min}=1.24/100=$ **0.0124 nm** (E máx = 100 keV).",
                   "fa-solid fa-arrow-down-short-wide", True),
            _ficha("Eficiencia del tubo",
                   r"$$\eta \approx 1.1\times10^{-9}\,Z\,V$$",
                   "$Z$ número atómico del ánodo (W = 74), $V$ tensión en voltios. Casi toda la energía se "
                   "convierte en **calor**: por eso el ánodo rota y se refrigera.",
                   "W a 100 kV: $\\eta = 1.1\\times10^{-9}\\cdot74\\cdot10^5\\approx$ **0.8 %** → 99.2 % es calor.",
                   "fa-solid fa-temperature-high"),
            _ficha("Intensidad y técnica radiográfica",
                   r"$$I \propto \text{mAs}\cdot\text{kVp}^2\cdot Z \qquad \text{mAs}=\text{mA}\times t$$",
                   "Los **mAs** controlan la cantidad de fotones (densidad/ruido); el **kVp** controla la "
                   "energía (penetración/contraste) y también la cantidad.",
                   "Regla del 15 %: subir el kVp un 15 % ≈ duplicar la exposición → se pueden reducir los "
                   "mAs a la mitad.", "fa-solid fa-bolt", True),
            _ficha("Unidades de calor (ánodo)",
                   r"$$\text{HU}=k\cdot\text{kVp}\cdot\text{mA}\cdot t$$",
                   "$k$ = 1.0 (monofásico), 1.35 (trifásico), 1.4 (alta frecuencia). Sirve para no superar la "
                   "capacidad térmica del tubo.",
                   "Alta frecuencia, 80 kVp, 200 mA, 0.1 s: HU = 1.4·80·200·0.1 = **2 240 HU**.",
                   "fa-solid fa-fire"),
            _ficha("Inverso del cuadrado",
                   r"$$\frac{I_1}{I_2}=\left(\frac{d_2}{d_1}\right)^2$$",
                   "La intensidad cae con el cuadrado de la distancia al foco (fuente puntual).",
                   "Pasar de 100 a 180 cm: $I_2 = I_1(100/180)^2 =$ **0.31 I₁** → hay que multiplicar los mAs "
                   "por 3.24.", "fa-solid fa-ruler-horizontal", True),
        ]),
    ], className="teoria-section")


def seccion_formulas_formacion():
    return html.Div([
        _md("Las ecuaciones que explican **cómo se forma** la imagen: atenuación, interacciones, contraste, "
            "geometría y calidad de imagen."),
        _grid([
            _ficha("Atenuación (Beer-Lambert)",
                   r"$$I=I_0\,e^{-\mu x}\qquad \text{CHR}=\frac{\ln2}{\mu}=\frac{0.693}{\mu}$$",
                   "$\\mu$ coeficiente lineal (cm⁻¹), $x$ espesor. Para varios tejidos: "
                   "$I=I_0\\,e^{-\\sum_i\\mu_i x_i}$ → la imagen es la **proyección** de los $\\mu$.",
                   "Tejido blando a 60 keV ($\\mu\\approx0.218$ cm⁻¹), 20 cm: $I/I_0=e^{-4.36}\\approx$ **1.3 %**.",
                   "fa-solid fa-wave-square", True),
            _ficha("Efecto fotoeléctrico",
                   r"$$\tau\propto\frac{\rho\,Z^{3}}{E^{3}}$$",
                   "El fotón es **absorbido** por completo por un electrón de capa interna. Domina a **baja "
                   "energía** y en materiales de **Z alto** (hueso, contraste yodado, plomo). Aporta contraste "
                   "y dosis.", "Duplicar la energía reduce τ unas **8 veces** (2³).", "fa-solid fa-atom"),
            _ficha("Efecto Compton",
                   r"$$E'=\frac{E}{1+\frac{E}{m_ec^2}(1-\cos\theta)}\qquad \sigma_C\propto\rho_e$$",
                   "El fotón cede **parte** de su energía y se **desvía** un ángulo $\\theta$ "
                   "($m_ec^2$ = 511 keV). Casi no depende de $Z$: produce **radiación dispersa** que vela la "
                   "imagen y irradia al personal.",
                   "Fotón de 80 keV desviado 90°: $E'=80/(1+80/511)=$ **69.2 keV**.", "fa-solid fa-shuffle"),
            _ficha("Contraste del sujeto",
                   r"$$C=\frac{I_A-I_B}{I_A}\approx 1-e^{-(\mu_B-\mu_A)\,x}$$",
                   "Depende de la **diferencia** de coeficientes, del espesor y de la energía (kVp).",
                   "Hueso vs tejido, 1 cm a 30 keV efectivos: C ≈ 1 − e^{−(2.56−0.40)} ≈ **0.88**.",
                   "fa-solid fa-circle-half-stroke", True),
            _ficha("Magnificación geométrica",
                   r"$$M=\frac{\text{DFI}}{\text{DFO}}=\frac{\text{DFI}}{\text{DFI}-\text{DOI}}$$",
                   "DFI distancia foco-imagen, DFO foco-objeto, DOI objeto-imagen. Por eso el tórax se hace "
                   "**PA a 180 cm**: el corazón queda cerca del detector y casi no se magnifica.",
                   "DFI 100 cm, corazón a 15 cm del detector (AP): M = 100/85 = **1.18** (18 % más grande).",
                   "fa-solid fa-magnifying-glass-plus"),
            _ficha("Penumbra (borrosidad geométrica)",
                   r"$$P=F\cdot\frac{\text{DOI}}{\text{DFO}}$$",
                   "$F$ tamaño del foco. Foco fino y objeto pegado al detector → bordes más nítidos.",
                   "Foco 1.2 mm, DOI 10 cm, DFO 90 cm: P = 1.2·10/90 = **0.13 mm**.", "fa-solid fa-circle-dot"),
            _ficha("Razón de rejilla",
                   r"$$r=\frac{h}{D}$$",
                   "$h$ altura de las láminas, $D$ separación. Mayor $r$ elimina más radiación dispersa pero "
                   "exige más mAs (factor de Bucky).", "h = 2.4 mm, D = 0.2 mm → r = **12:1**.",
                   "fa-solid fa-grip-lines-vertical"),
            _ficha("Ruido cuántico y SNR",
                   r"$$\sigma=\sqrt{N}\qquad \text{SNR}=\sqrt{N}\qquad \text{CNR}=\frac{|S_A-S_B|}{\sigma}$$",
                   "Los fotones siguen una distribución de **Poisson**. Duplicar el SNR exige **4×** la dosis.",
                   "N = 400 fotones/píxel: SNR = 20. Con N = 1600: SNR = **40**.", "fa-solid fa-braille", True),
            _ficha("Eficiencia cuántica detectiva (DQE)",
                   r"$$\text{DQE}(f)=\frac{\text{SNR}_{\text{salida}}^2(f)}{\text{SNR}_{\text{entrada}}^2(f)}$$",
                   "Qué fracción de la información de los fotones conserva el detector. DR de panel plano: "
                   "DQE ≈ 0.6–0.7; CR: ≈ 0.3.", "", "fa-solid fa-microchip"),
            _ficha("Muestreo y profundidad de bits",
                   r"$$f_{N}=\frac{1}{2\Delta x}\qquad \text{niveles}=2^{b}$$",
                   "$\\Delta x$ tamaño de píxel, $b$ bits por píxel.",
                   "Píxel de 0.14 mm: $f_N$ = **3.6 pl/mm**. 14 bits = **16 384** grises.",
                   "fa-solid fa-table-cells", True),
        ]),
        _aviso("Estas mismas ideas reaparecen en la IA del paper: el preprocesamiento de TorchXRayVision usa los "
               "bits del detector (2^b − 1) para normalizar la imagen.", "info"),
    ], className="teoria-section")
