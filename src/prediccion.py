"""Machine learning: predicción de la espera semafórica a partir del flujo vehicular.

Idea: en el estudio de campo se midió, en cada nodo, el conteo vehicular (30 min en hora
punta) y la espera semafórica. Aquí se ajusta una **regresión lineal simple**

    espera_seg = a · flujo_total + b

y se usa para (1) estimar la espera cuando cambia la demanda y (2) incorporar esa espera
al peso de las aristas, de modo que Dijkstra minimice el tiempo *real* (recorrido + espera).

Limitación importante: son solo 5 observaciones (un único miércoles, 7:30–8:00 a. m.).
El modelo es un estudio piloto; por eso se valida con validación cruzada dejando uno fuera
(Leave-One-Out) y no se usa para extrapolar lejos del rango observado (192–445 veh).
"""
import numpy as np
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import LeaveOneOut, cross_val_predict

from .datos import ARISTAS, CONTEO


def flujo_total(datos_nodo):
    """Autos + buses + motos contados en 30 min en un nodo."""
    return datos_nodo["autos"] + datos_nodo["buses"] + datos_nodo["motos"]


def construir_dataset(conteo=CONTEO):
    """Devuelve (nodos, X, y): X = flujo total por nodo, y = espera medida (s)."""
    nodos = list(conteo)
    X = np.array([[flujo_total(conteo[n])] for n in nodos], dtype=float)
    y = np.array([conteo[n]["espera_seg"] for n in nodos], dtype=float)
    return nodos, X, y


def ajustar_modelo(conteo=CONTEO):
    """Ajusta la regresión y devuelve (modelo, métricas)."""
    _, X, y = construir_dataset(conteo)
    modelo = LinearRegression().fit(X, y)
    pred_loo = cross_val_predict(LinearRegression(), X, y, cv=LeaveOneOut())
    metricas = {
        "pendiente_s_por_veh": float(modelo.coef_[0]),
        "intercepto_s": float(modelo.intercept_),
        "r2": float(modelo.score(X, y)),
        "mae_loo_s": float(np.mean(np.abs(pred_loo - y))),
        "n": len(y),
    }
    return modelo, metricas


def predecir_espera_seg(modelo, flujo):
    """Espera estimada (s) para un flujo dado; nunca negativa."""
    return max(0.0, float(modelo.predict([[flujo]])[0]))


def esperas_por_nodo(modelo, factor_demanda=1.0, conteo=CONTEO):
    """Espera estimada (minutos) en cada nodo si el flujo se multiplica por `factor_demanda`."""
    return {
        n: predecir_espera_seg(modelo, flujo_total(d) * factor_demanda) / 60.0
        for n, d in conteo.items()
    }


def aristas_con_espera(esperas_min, aristas=ARISTAS):
    """Suma a cada arista (u, v, t) la mitad de la espera de cada extremo.

    Así, en un camino, cada nodo intermedio aporta su espera completa y los extremos
    (origen y destino) aportan la mitad: el costo del camino incluye recorrido + semáforos.
    """
    return [(u, v, t + (esperas_min[u] + esperas_min[v]) / 2.0) for u, v, t in aristas]


def sensibilidad_demanda(origen, destino, factores=(0.8, 1.0, 1.2, 1.5, 2.0), conteo=CONTEO):
    """¿Cambia la ruta óptima si la demanda sube o baja? Devuelve una fila por factor."""
    from .dijkstra import construir_grafo, dijkstra, reconstruir_camino

    modelo, _ = ajustar_modelo(conteo)
    filas = []
    for f in factores:
        grafo = construir_grafo(aristas_con_espera(esperas_por_nodo(modelo, f, conteo)))
        dist, pred, _ = dijkstra(grafo, origen)
        filas.append({
            "factor": f,
            "camino": reconstruir_camino(pred, origen, destino),
            "tiempo_min": dist[destino],
        })
    return filas


def figura_regresion(ruta_salida="figuras/fig8_regresion_espera.png", conteo=CONTEO):
    """Dispersión flujo vs. espera con la recta ajustada (para el README / informe)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    nodos, X, y = construir_dataset(conteo)
    modelo, m = ajustar_modelo(conteo)
    xs = np.linspace(X.min() * 0.9, X.max() * 1.1, 50).reshape(-1, 1)

    fig, ax = plt.subplots(figsize=(7, 4.5))
    ax.scatter(X.ravel(), y, s=60, zorder=3, label="Datos de campo")
    for n, x_i, y_i in zip(nodos, X.ravel(), y):
        ax.annotate(n, (x_i, y_i), textcoords="offset points", xytext=(6, 6))
    ax.plot(xs.ravel(), modelo.predict(xs), "--", label=f"Regresión lineal (R² = {m['r2']:.2f})")
    ax.set_xlabel("Flujo vehicular en 30 min (vehículos)")
    ax.set_ylabel("Espera semafórica (s)")
    ax.set_title("Predicción de la espera semafórica según el flujo (n = 5)")
    ax.grid(alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(ruta_salida, dpi=150)
    plt.close(fig)
    return ruta_salida
