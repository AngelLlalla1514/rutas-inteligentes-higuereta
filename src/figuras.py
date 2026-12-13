"""Generación de las figuras del informe con Matplotlib."""
import os

import matplotlib

matplotlib.use("Agg")  # backend sin ventana: guarda directamente en archivos
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse, FancyArrowPatch, FancyBboxPatch

from .datos import ARISTAS, CONTEO, ENCUESTA, NODOS, POS_GRAFO, VECTORES
from .vectores import magnitud

AZUL = "#4472C4"      # azul UPN
NARANJA = "#ED7D31"   # naranja UPN
VERDE = "#2E9E4F"
VERDE_OSC = "#1B5E20"
ROJO = "#C00000"
GRIS = "#A6A6A6"
DPI = 200


def _guardar(fig, carpeta, nombre):
    os.makedirs(carpeta, exist_ok=True)
    ruta = os.path.join(carpeta, nombre)
    fig.savefig(ruta, dpi=DPI, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return ruta


def _dibujar_grafo(ax, color_arista=None, color_nodo=None, grosor=None, pesos=True):
    """Dibuja el grafo ponderado con las posiciones esquemáticas del informe."""
    color_arista = color_arista or {}
    grosor = grosor or {}
    for u, v, w in ARISTAS:
        (x1, y1), (x2, y2) = POS_GRAFO[u], POS_GRAFO[v]
        clave = frozenset((u, v))
        ax.plot([x1, x2], [y1, y2], color=color_arista.get(clave, "#7F7F7F"),
                lw=grosor.get(clave, 2.2), zorder=1, solid_capstyle="round")
        if pesos:
            ax.text((x1 + x2) / 2, (y1 + y2) / 2, f"{w} min", ha="center", va="center",
                    fontsize=9, zorder=3,
                    bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#BFBFBF"))
    for n, (x, y) in POS_GRAFO.items():
        ax.scatter([x], [y], s=900, color=(color_nodo or {}).get(n, AZUL),
                   edgecolor="white", linewidth=2, zorder=4)
        ax.text(x, y, n, ha="center", va="center", color="white",
                fontsize=11, fontweight="bold", zorder=5)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_xlim(-2.2, 7.2)
    ax.set_ylim(-3.2, 3.2)


def fig_ubicacion_nodos(carpeta):
    """Figura 1. Esquema de ubicación de los nodos según sus coordenadas GPS."""
    fig, ax = plt.subplots(figsize=(8, 5.2))
    xy = {n: (d["lon"], d["lat"]) for n, d in NODOS.items()}
    rutas = {"R1": (["N1", "N2", "N4"], AZUL), "R2": (["N1", "N3", "N4"], NARANJA)}
    for u, v, _ in ARISTAS:
        ax.plot(*zip(xy[u], xy[v]), color="#D0D0D0", lw=1.5, zorder=1)
    for nombre, (ruta, color) in rutas.items():
        xs, ys = zip(*[xy[n] for n in ruta])
        etiqueta = "Ruta actual (N1→N2→N4)" if nombre == "R1" else "Ruta óptima (N1→N3→N4)"
        ax.plot(xs, ys, color=color, lw=3.5, zorder=2, label=etiqueta, alpha=0.9)
    for n, (x, y) in xy.items():
        ax.scatter([x], [y], s=260, color=ROJO if n in ("N1", "N4") else AZUL,
                   edgecolor="white", linewidth=1.5, zorder=3)
        desplazamiento = (0, -34) if n == "N3" else (0, 14)
        ax.annotate(f"{n}\n{NODOS[n]['nombre']}", (x, y), textcoords="offset points",
                    xytext=desplazamiento, ha="center", fontsize=8,
                    bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#BFBFBF"))
    ax.ticklabel_format(useOffset=False, style="plain")
    ax.set_xlabel("Longitud (°)")
    ax.set_ylabel("Latitud (°)")
    ax.set_title("Ubicación de los nodos de estudio (coordenadas GPS)", fontsize=12)
    ax.grid(alpha=0.25)
    ax.margins(0.18)
    ax.legend(loc="lower right", fontsize=9)
    return _guardar(fig, carpeta, "fig1_ubicacion_nodos.png")


def fig_grafo_ponderado(carpeta):
    """Figura 2. Grafo ponderado G = (V, E, w); N1 y N4 en rojo (origen/destino)."""
    fig, ax = plt.subplots(figsize=(8, 5))
    _dibujar_grafo(ax, color_nodo={"N1": ROJO, "N4": ROJO})
    ax.set_title("Grafo ponderado de la red vial (peso = tiempo de viaje en minutos)",
                 fontsize=12)
    return _guardar(fig, carpeta, "fig2_grafo_ponderado.png")


def _flecha(ax, p, q, rad=0.0, color="#404040", estilo="-|>", ls="-", lw=1.8):
    ax.add_patch(FancyArrowPatch(p, q, connectionstyle=f"arc3,rad={rad}",
                                 arrowstyle=estilo, mutation_scale=16, color=color,
                                 lw=lw, linestyle=ls, zorder=2, shrinkA=0, shrinkB=0))


def fig_estados_semaforicos(carpeta):
    """Figura 3. Diagrama de estados del sistema semafórico."""
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.set_xlim(-2.6, 10.6)
    ax.set_ylim(-4.6, 2.6)
    ax.axis("off")
    estados = {
        "F1": (0.0, 0.0, "FASE 1\nA=1, B=0, C=0\nsin conflicto"),
        "T": (4.0, 0.0, "TRANSICIÓN\nA=0, B=0, C=0\nsin conflicto"),
        "F2": (8.0, 0.0, "FASE 2\nA=0, B=1, C=1\nsin conflicto"),
    }
    for _, (x, y, txt) in estados.items():
        ax.add_patch(Ellipse((x, y), 3.3, 2.0, fc="#FBE5D6", ec=NARANJA, lw=2, zorder=3))
        ax.text(x, y, txt, ha="center", va="center", fontsize=9, zorder=4)
    # Ciclo: FASE 1 → TRANSICIÓN → FASE 2 → TRANSICIÓN → FASE 1
    _flecha(ax, (1.55, 0.35), (2.35, 0.35), rad=-0.35)
    _flecha(ax, (5.65, 0.35), (6.35, 0.35), rad=-0.35)
    _flecha(ax, (6.35, -0.35), (5.65, -0.35), rad=-0.35)
    _flecha(ax, (2.35, -0.35), (1.55, -0.35), rad=-0.35)
    # Nodo de conflicto
    ax.add_patch(FancyBboxPatch((1.0, -4.3), 6.0, 1.3, boxstyle="round,pad=0.1",
                                fc="#F8D7DA", ec=ROJO, lw=2, zorder=3))
    ax.text(4.0, -3.65, "CONFLICTO\nCnf = (A ∧ B) ∨ (¬B ∧ C)", ha="center", va="center",
            fontsize=10, fontweight="bold", color=ROJO, zorder=4)
    for x in (0.0, 4.0, 8.0):
        destino = (min(max(x, 1.6), 6.4), -3.0)
        _flecha(ax, (x, -1.05), destino, color=ROJO, ls="--", lw=1.4)
    ax.text(4.0, -1.8, "cualquier estado que haga Cnf = 1", ha="center", fontsize=8,
            color=ROJO, style="italic",
            bbox=dict(fc="white", ec="none", pad=1))
    ax.set_title("Diagrama de estados del sistema semafórico", fontsize=12)
    return _guardar(fig, carpeta, "fig3_estados_semaforicos.png")


def fig_modelo_vectorial(carpeta):
    """Figura 4. Rutas R1 (azul) y R2 (naranja) como vectores en R² (metros)."""
    fig, ax = plt.subplots(figsize=(9, 5.6))
    pts = {"N1": (0, 0), "N2": (450, 80), "N4": (800, -50), "N3": (-120, -220),
           "N5": (650, 240)}
    ruta = {"v1": AZUL, "v2": AZUL, "v3": NARANJA, "v4": NARANJA, "v5": GRIS}
    for clave, (u, v, vec) in VECTORES.items():
        p, q = pts[u], pts[v]
        _flecha(ax, p, q, color=ruta[clave], lw=2.6, ls="--" if clave == "v5" else "-")
        mx, my = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        desplazamiento = {"v1": (0, 38), "v2": (30, 36), "v3": (-55, -10),
                          "v4": (0, -42), "v5": (38, 18)}[clave]
        ax.text(mx + desplazamiento[0], my + desplazamiento[1],
                f"{clave} = {vec}\n|{clave}| ≈ {magnitud(vec):.0f} m",
                ha="center", va="center", fontsize=8,
                bbox=dict(boxstyle="round,pad=0.25", fc="white", ec=ruta[clave]))
    _flecha(ax, pts["N1"], pts["N4"], color="#7F7F7F", lw=1.2, ls=":")
    for n, (x, y) in pts.items():
        ax.scatter([x], [y], s=120, color=ROJO if n == "N1" else AZUL, zorder=4,
                   edgecolor="white")
        dx, dy = (34, 24) if n == "N4" else (0, 22)
        ax.text(x + dx, y + dy, n, ha="center", fontsize=9, fontweight="bold", zorder=5)
    ax.scatter([800], [-50], marker="*", s=420, color="#FFC000", edgecolor="black",
               zorder=6)
    ax.annotate("Convergencia = N4 (800, −50)", (800, -50), textcoords="offset points",
                xytext=(-10, -34), ha="center", fontsize=9, fontweight="bold")
    ax.plot([], [], color=AZUL, lw=2.6, label="R1: N1→N2→N4 (ruta actual)")
    ax.plot([], [], color=NARANJA, lw=2.6, label="R2: N1→N3→N4 (ruta óptima)")
    ax.plot([], [], color=GRIS, lw=2.6, ls="--", label="R3: N2→N5")
    ax.set_xlabel("x (m)")
    ax.set_ylabel("y (m)")
    ax.set_title("Modelo vectorial de las rutas en R² (N1 = origen)", fontsize=12)
    ax.set_aspect("equal")
    ax.set_xlim(-260, 1000)
    ax.set_ylim(-330, 330)
    ax.grid(alpha=0.25)
    ax.legend(loc="upper left", fontsize=8)
    return _guardar(fig, carpeta, "fig4_modelo_vectorial.png")


def fig_ruta_optima(carpeta):
    """Figura 5. Ruta óptima de Dijkstra (N1→N3→N4) resaltada en verde."""
    fig, ax = plt.subplots(figsize=(8, 5))
    optimas = {frozenset(("N1", "N3")), frozenset(("N3", "N4"))}
    colores, grosores = {}, {}
    for u, v, _ in ARISTAS:
        clave = frozenset((u, v))
        colores[clave] = VERDE if clave in optimas else "#D0D0D0"
        grosores[clave] = 5 if clave in optimas else 2
    _dibujar_grafo(ax, color_arista=colores, grosor=grosores,
                   color_nodo={"N1": ROJO, "N4": VERDE_OSC, "N2": GRIS, "N5": GRIS,
                               "N3": AZUL})
    ax.set_title("Ruta óptima de Dijkstra: N1 → N3 → N4 = 5.0 min", fontsize=12,
                 color=VERDE_OSC, fontweight="bold")
    return _guardar(fig, carpeta, "fig5_ruta_optima.png")


def fig_encuesta(carpeta):
    """Figura 6. Resultados de la encuesta de validación (porcentaje por pregunta)."""
    fig, ax = plt.subplots(figsize=(9, 4.8))
    preguntas = sorted(ENCUESTA)
    total = 10
    ancho = 0.26
    series = [("Sí / Viable", AZUL, 0), ("No / Inviable", ROJO, 1), ("Tal vez", GRIS, 2)]
    for etiqueta, color, k in series:
        valores = [ENCUESTA[p][1][k] / total * 100 for p in preguntas]
        xs = [i + (k - 1) * ancho for i in range(len(preguntas))]
        barras = ax.bar(xs, valores, ancho, label=etiqueta, color=color)
        for b, v in zip(barras, valores):
            if v > 0:
                ax.text(b.get_x() + b.get_width() / 2, v + 1.5, f"{v:.0f}%",
                        ha="center", fontsize=8)
    ax.set_xticks(range(len(preguntas)))
    ax.set_xticklabels([f"P{p}" for p in preguntas])
    ax.set_ylim(0, 115)
    ax.set_ylabel("Porcentaje de respuestas (n = 10)")
    ax.set_xlabel("Pregunta de la encuesta de validación")
    ax.set_title("Resultados de la encuesta de validación", fontsize=12)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.2), fontsize=9, ncol=3,
              frameon=False)
    ax.grid(axis="y", alpha=0.25)
    return _guardar(fig, carpeta, "fig6_encuesta_validacion.png")


def fig_conteo(carpeta):
    """Figura extra. Volumen vehicular por nodo y tipo (30 min en hora punta)."""
    fig, ax = plt.subplots(figsize=(8.5, 4.6))
    nodos = list(CONTEO)
    base = [0] * len(nodos)
    for clave, etiqueta, color in (("autos", "Autos", AZUL), ("buses", "Buses/micros", NARANJA),
                                   ("motos", "Motos lineales", GRIS)):
        valores = [CONTEO[n][clave] for n in nodos]
        ax.bar(nodos, valores, bottom=base, label=etiqueta, color=color)
        base = [b + v for b, v in zip(base, valores)]
    for i, total in enumerate(base):
        ax.text(i, total + 6, str(total), ha="center", fontsize=9, fontweight="bold")
    ax.set_ylabel("Vehículos en 30 min")
    ax.set_title("Conteo vehicular por nodo y tipo de vehículo (hora punta)", fontsize=12)
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.25)
    ax.set_ylim(0, max(base) * 1.12)
    return _guardar(fig, carpeta, "fig7_conteo_vehicular.png")


def generar_todas(carpeta="figuras"):
    """Genera todas las figuras y devuelve la lista de rutas creadas."""
    return [
        fig_ubicacion_nodos(carpeta),
        fig_grafo_ponderado(carpeta),
        fig_estados_semaforicos(carpeta),
        fig_modelo_vectorial(carpeta),
        fig_ruta_optima(carpeta),
        fig_encuesta(carpeta),
        fig_conteo(carpeta),
    ]
