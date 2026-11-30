"""
Genera las figuras educativas de Fundamentos y Formación de imagen con la
paleta de la plataforma (verdes oscuros + acento coral).

    python pruebas/generar_figuras.py

Crea / reemplaza:
    assets/teoria/colimacion.png
    assets/teoria/filtracion.png       (espectro REAL calculado con el Laboratorio)
    assets/formacion/detectores.png
    assets/formacion/formacion_imagen.png
"""

import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Ellipse, Rectangle

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

OSC, VER, CLA, CRE, ACE, AZU, AMB = "#1E3A31", "#2F6B57", "#9CC9B4", "#FFFBF7", "#E07A5F", "#3D7EA6", "#E9A23B"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 13})


def caja(ax, x, y, w, h, titulo, sub="", color=VER, txt="white"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc=color, ec="none"))
    ax.text(x + w / 2, y + h * (0.62 if sub else 0.5), titulo, ha="center", va="center", color=txt,
            fontsize=14, fontweight="bold")
    if sub:
        ax.text(x + w / 2, y + h * 0.3, sub, ha="center", va="center", color=txt, fontsize=10.5)


def flecha(ax, x1, y1, x2, y2, color=OSC):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=22, lw=2.4, color=color))


def guardar(fig, ruta):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta, dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)
    print("ok", ruta.relative_to(RAIZ))


# ------------------------------------------------------------------ COLIMACIÓN
def colimacion():
    fig, axes = plt.subplots(1, 2, figsize=(12, 7.2))
    for ax, colimado in zip(axes, (False, True)):
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 12)
        ax.axis("off")
        ax.add_patch(FancyBboxPatch((3.6, 10.4), 2.8, 1.1, boxstyle="round,pad=0.05", fc=OSC, ec="none"))
        ax.text(5, 10.95, "Tubo de RX", ha="center", va="center", color="white", fontweight="bold")
        ax.plot(5, 10.4, "o", color=ACE, ms=9)
        ab = 0.9 if colimado else 3.6
        if colimado:
            for xs in ((2.4, 4.55), (5.45, 7.6)):
                ax.add_patch(Rectangle((xs[0], 9.2), xs[1] - xs[0], 0.45, fc="#555", ec="none"))
            ax.text(8.1, 9.42, "Láminas de\nplomo", va="center", fontsize=10.5, color="#333")
        haz = Polygon([[5, 10.4], [5 - ab, 2.2], [5 + ab, 2.2]], closed=True, fc=AMB, alpha=0.35, ec=AMB, lw=1.5)
        ax.add_patch(haz)
        ax.add_patch(Ellipse((5, 4.6), 7.4, 2.6, fc=CLA, ec=VER, lw=2))
        ax.text(5, 4.6, "Paciente", ha="center", va="center", color=OSC, fontweight="bold")
        ax.add_patch(Rectangle((0.8, 1.4), 8.4, 0.55, fc=OSC))
        ax.text(5, 0.85, "Detector", ha="center", color=OSC, fontweight="bold")
        n = 9 if not colimado else 2
        import numpy as np
        rng = np.random.default_rng(4)
        for _ in range(n):
            x0 = 5 + rng.uniform(-ab * 0.55, ab * 0.55)
            x1 = x0 + rng.choice([-1, 1]) * rng.uniform(1.4, 2.8)
            ax.add_patch(FancyArrowPatch((x0, 4.4), (x1, 2.05), arrowstyle="-|>", mutation_scale=12,
                                         lw=1.6, color=ACE, linestyle="--"))
        titulo = "Con colimación" if colimado else "Sin colimación"
        detalle = ("Campo = zona de interés\nmenos dispersa → más contraste\ny menos dosis" if colimado else
                   "Campo amplio\nmás volumen irradiado → más\nradiación dispersa (flechas)")
        ax.text(5, 12.25, titulo, ha="center", fontsize=17, fontweight="bold", color=VER if colimado else ACE)
        ax.text(5, 7.4, detalle, ha="center", va="center", fontsize=11, color=OSC,
                bbox=dict(boxstyle="round,pad=0.4", fc="white", ec=CLA))
    guardar(fig, RAIZ / "assets/teoria/colimacion.png")


# ------------------------------------------------------------------ FILTRACIÓN
def filtracion():
    import numpy as np
    from modulos.laboratorio_fisica import espectro
    fig = plt.figure(figsize=(12.5, 6.2))
    ax0 = fig.add_axes([0.0, 0.05, 0.36, 0.9])
    ax0.set_xlim(0, 10)
    ax0.set_ylim(0, 12)
    ax0.axis("off")
    ax0.add_patch(FancyBboxPatch((3.3, 10.2), 3.4, 1.2, boxstyle="round,pad=0.05", fc=OSC))
    ax0.text(5, 10.8, "Tubo de RX", ha="center", va="center", color="white", fontweight="bold")
    for i, (x, c) in enumerate([(3.9, AZU), (4.6, ACE), (5.3, AZU), (6.0, ACE)]):
        ax0.add_patch(FancyArrowPatch((x, 10.1), (x, 7.1), arrowstyle="-|>", mutation_scale=16, lw=2.2, color=c))
    ax0.add_patch(Rectangle((2.6, 6.3), 4.8, 0.7, fc="#B8C4CC", ec="#7A8A94", lw=1.5))
    ax0.text(5, 6.65, "Filtro de aluminio", ha="center", va="center", fontsize=11.5, fontweight="bold", color=OSC)
    for x in (3.9, 5.3):
        ax0.add_patch(FancyArrowPatch((x, 6.2), (x, 2.4), arrowstyle="-|>", mutation_scale=16, lw=2.2, color=AZU))
    ax0.plot([4.6, 6.0], [6.15, 6.15], "x", color=ACE, ms=12, mew=3)
    ax0.text(5, 1.6, "Haz «endurecido»", ha="center", fontsize=13, fontweight="bold", color=VER)
    ax0.text(5, 0.6, "azul = alta energía · coral = baja energía", ha="center", fontsize=10, color="#444")

    ax = fig.add_axes([0.43, 0.14, 0.55, 0.74])
    E, I0 = espectro(80, 10, 0)
    _, I3 = espectro(80, 10, 4)
    sel = E >= 20                      # los datos de atenuación empiezan en 20 keV
    E, I0, I3 = E[sel], I0[sel], I3[sel]
    m = I0.max()
    ax.fill_between(E, I0 / m, color=ACE, alpha=0.25)
    ax.plot(E, I0 / m, color=ACE, lw=2.5, label="Sin filtro añadido")
    ax.fill_between(E, I3 / m, color=AZU, alpha=0.30)
    ax.plot(E, I3 / m, color=AZU, lw=2.5, label="Con 4 mm de Al")
    for I, c in ((I0, ACE), (I3, AZU)):
        em = float((E * I).sum() / I.sum())
        ax.axvline(em, color=c, ls="--", lw=1.6)
        if c == ACE:
            ax.text(em - 1, 0.18, f"E media\n{em:.0f} keV", color=c, fontsize=10.5, fontweight="bold", ha="right")
        else:
            ax.text(em + 1, 0.18, f"E media\n{em:.0f} keV", color=c, fontsize=10.5, fontweight="bold")
    ax.set_xlabel("Energía del fotón (keV)")
    ax.set_ylabel("Nº de fotones (relativo)")
    ax.set_title("Espectro de 80 kVp: el filtro elimina los fotones de baja energía", fontsize=13.5, color=OSC)
    ax.set_xlim(20, 82)
    ax.set_ylim(0, 1.05)
    ax.grid(alpha=0.25)
    ax.legend(frameon=False, loc="upper right")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    guardar(fig, RAIZ / "assets/teoria/filtracion.png")


# ------------------------------------------------------------------ DETECTORES
def detectores():
    fig, ax = plt.subplots(figsize=(13, 8))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 9.6)
    ax.axis("off")
    columnas = [
        ("DR indirecto", VER, ["Rayos X", "Centelleador\nCsI:Tl", "Luz visible", "Fotodiodo\na-Si", "Matriz TFT\n→ píxeles"]),
        ("DR directo", AZU, ["Rayos X", "Fotoconductor\na-Se", "Carga eléctrica", "Matriz TFT\n→ píxeles"]),
        ("CR (placa de fósforo)", AMB, ["Rayos X", "Placa BaFBr:Eu\n(guarda energía)", "Lector láser\n→ luz", "Fotomultiplicador\n+ ADC"]),
    ]
    for i, (titulo, color, pasos) in enumerate(columnas):
        x = 0.4 + i * 4.3
        ax.text(x + 1.9, 9.15, titulo, ha="center", fontsize=16, fontweight="bold", color=color)
        alto = 1.05
        sep = (8.4 - len(pasos) * alto) / (len(pasos) - 1) + alto
        for j, p in enumerate(pasos):
            y = 7.6 - j * sep
            fc = color if j not in (0,) else OSC
            caja(ax, x, y, 3.8, alto, p.split("\n")[0], p.split("\n")[1] if "\n" in p else "", fc)
            if j < len(pasos) - 1:
                flecha(ax, x + 1.9, y - 0.02, x + 1.9, y - sep + alto + 0.04, color)
    ax.text(6.5, -0.15, "Indirecto: más usado (alta eficiencia) · Directo: más nítido (sin dispersión de luz) · "
            "CR: digitaliza en dos pasos", ha="center", fontsize=11, color="#444")
    guardar(fig, RAIZ / "assets/formacion/detectores.png")


# ------------------------------------------------------------------ FORMACIÓN DE LA IMAGEN
def formacion():
    fig, ax = plt.subplots(figsize=(13, 7.6))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 7.6)
    ax.axis("off")
    fila1 = [("1 · Tubo", "genera el haz\n(kVp, mAs)", OSC), ("2 · Paciente", "atenuación\nI = I₀·e^(−μx)", VER),
             ("3 · Detector", "fotones → carga\neléctrica", AZU)]
    fila2 = [("4 · Conversión A/D", "carga → número\n(12–16 bits)", AMB), ("5 · Matriz de píxeles", "~3000 × 3000\nvalores", VER),
             ("6 · Imagen", "valores → grises\n+ procesamiento", OSC)]
    w, h = 3.4, 2.0
    xs = [0.5, 4.8, 9.1]
    for k, (t, s, c) in enumerate(fila1):
        caja(ax, xs[k], 5.0, w, h, t, s.replace("\n", "  ") if False else s, c)
        if k < 2:
            flecha(ax, xs[k] + w + 0.05, 6.0, xs[k + 1] - 0.05, 6.0)
    flecha(ax, xs[2] + w / 2, 4.95, xs[2] + w / 2, 3.05)
    for k, (t, s, c) in enumerate(reversed(fila2)):
        x = xs[k]
        caja(ax, x, 1.0, w, h, t, s, c)
    flecha(ax, xs[2] - 0.05, 2.0, xs[1] + w + 0.05, 2.0)
    flecha(ax, xs[1] - 0.05, 2.0, xs[0] + w + 0.05, 2.0)
    ax.text(6.5, 0.3, "Cada etapa transforma la energía del haz hasta convertirla en una imagen digital",
            ha="center", fontsize=12, color="#444")
    guardar(fig, RAIZ / "assets/formacion/formacion_imagen.png")


if __name__ == "__main__":
    colimacion()
    filtracion()
    detectores()
    formacion()
