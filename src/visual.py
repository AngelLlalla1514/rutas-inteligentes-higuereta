"""Figuras dinámicas para la app web (devuelven la figura, no la guardan)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .datos import NODOS, POS_GRAFO

AZUL, ROJO, VERDE, VERDE_OSC, GRIS = "#4472C4", "#C00000", "#2E9E4F", "#1B5E20", "#A6A6A6"


def figura_ruta(aristas, camino, origen, destino, tema="claro"):
    """Dibuja el grafo con los pesos actuales y resalta `camino` en verde."""
    oscuro = tema == "oscuro"
    fondo = "#0E1117" if oscuro else "white"
    texto = "#E5E7EB" if oscuro else "#555555"
    arista_gris = "#4B5563" if oscuro else "#D0D0D0"
    caja = dict(boxstyle="round,pad=0.2", fc="#1A1F2B" if oscuro else "white",
                ec="#4B5563" if oscuro else "#BFBFBF")
    en_camino = {frozenset(par) for par in zip(camino, camino[1:])}
    fig, ax = plt.subplots(figsize=(7.5, 4.6), facecolor=fondo)
    ax.set_facecolor(fondo)
    for u, v, w in aristas:
        (x1, y1), (x2, y2) = POS_GRAFO[u], POS_GRAFO[v]
        optima = frozenset((u, v)) in en_camino
        ax.plot([x1, x2], [y1, y2], color=VERDE if optima else arista_gris,
                lw=5 if optima else 2, zorder=1, solid_capstyle="round")
        ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{w:g} min", ha="center", va="center",
                fontsize=9, zorder=3, color=texto if oscuro else "black", bbox=caja)
    for n, (x, y) in POS_GRAFO.items():
        color = ROJO if n == origen else VERDE_OSC if n == destino else (
            AZUL if n in camino else GRIS)
        ax.scatter([x], [y], s=850, color=color, edgecolor="white", linewidth=2, zorder=4)
        ax.text(x, y, n, ha="center", va="center", color="white", fontsize=11,
                fontweight="bold", zorder=5)
        ax.text(x, y - 0.55, NODOS[n]["nombre"].replace(" – ", "\n"), ha="center",
                va="top", fontsize=6.5, color=texto, zorder=5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-2.4, 7.4)
    ax.set_ylim(-3.4, 3.2)
    fig.tight_layout()
    return fig
