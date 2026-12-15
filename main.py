"""Rutas Inteligentes — Óvalo Higuereta (Lima).

Reproduce en código todo el modelo del informe técnico:
  1. Grafo ponderado, grados y lema del apretón de manos.
  2. Algoritmo de Dijkstra con tabla de iteraciones.
  3. Álgebra de Boole del sistema semafórico (tabla de verdad y simplificación).
  4. Modelo vectorial de las rutas (magnitudes, ángulos, proyección, intersección).
  5. Comparación de rutas y mejora porcentual.
  6. Machine learning: regresión espera semafórica vs. flujo y sensibilidad de la ruta.
  7. Figuras del informe (carpeta `figuras/`).

Uso:
    python main.py                 # imprime resultados y genera las figuras
    python main.py --sin-figuras   # solo imprime resultados
"""
import argparse
import math

from src import analisis, boole, prediccion, vectores
from src.datos import ARISTAS, CONTEO, EXPERIMENTO, NODOS, VECTORES
from src.dijkstra import (construir_grafo, dijkstra, grados, matriz_adyacencia,
                          reconstruir_camino)


def _fmt(x):
    return "∞" if math.isinf(x) else f"{x:g}"


def seccion(titulo):
    print(f"\n{'=' * 70}\n{titulo}\n{'=' * 70}")


def main(generar_figuras=True):
    nodos = list(NODOS)
    grafo = construir_grafo(ARISTAS)

    seccion("1. GRAFO PONDERADO")
    matriz = matriz_adyacencia(grafo, nodos)
    print("      " + "".join(f"{n:>6}" for n in nodos))
    for n, fila in zip(nodos, matriz):
        print(f"{n:>6}" + "".join(f"{_fmt(x):>6}" for x in fila))
    gr = grados(grafo)
    print("\nGrados:", gr)
    print(f"Σ deg(v) = {sum(gr.values())}  |  2·|E| = {2 * len(ARISTAS)}  "
          f"→ {'✔ coincide' if sum(gr.values()) == 2 * len(ARISTAS) else '✘ no coincide'}")

    seccion("2. ALGORITMO DE DIJKSTRA (origen N1, destino N4)")
    dist, pred, pasos = dijkstra(grafo, "N1")
    print(f"{'Iteración':<10}{'Visitado':<10}" + "".join(f"d({n}){'':<3}" for n in nodos))
    for i, (nodo, d) in enumerate(pasos, start=1):
        print(f"{i:<10}{nodo:<10}" + "".join(f"{_fmt(d[n]):<7}" for n in nodos))
    camino = reconstruir_camino(pred, "N1", "N4")
    print(f"\nRuta óptima: {' → '.join(camino)}  |  tiempo total = {dist['N4']} min")

    seccion("3. ÁLGEBRA DE BOOLE — SISTEMA SEMAFÓRICO")
    print(" A  B  C | ¿Conflicto? | Causa")
    for a, b, c, conflicto, causa in boole.tabla_verdad():
        print(f" {a}  {b}  {c} | {'SÍ' if conflicto else 'NO':^11} | {causa}")
    print("\nCnf simplificada = (A ∧ B) ∨ (¬B ∧ C)")
    print("¿Equivale a la forma canónica en las 8 filas?", boole.verificar_equivalencia())

    seccion("4. MODELO VECTORIAL (metros)")
    for clave, (u, v, vec) in VECTORES.items():
        print(f"{clave} {u}→{v}: {vec}  |v| = {vectores.magnitud(vec):7.1f} m   "
              f"θ = {vectores.angulo_con_eje_x(vec):7.1f}°")
    v1, v2, v3, v4 = (VECTORES[k][2] for k in ("v1", "v2", "v3", "v4"))
    print(f"\nÁngulo entre v1 y v3: {vectores.angulo_entre(v1, v3):.1f}°")
    print(f"Proyección escalar de v2 sobre v1: {vectores.proyeccion_escalar(v2, v1):.3f}")
    t, s, punto = vectores.interseccion_rectas((0, 0), (800, -50), (-120, -220), (920, 170))
    print(f"Intersección de las rutas: t = {t:g}, s = {s:g}, punto = {punto} (= N4)")
    r1 = vectores.magnitud(v1) + vectores.magnitud(v2)
    r2 = vectores.magnitud(v3) + vectores.magnitud(v4)
    print(f"Longitud R1 (actual): {r1:.0f} m  |  R2 (óptima): {r2:.0f} m  (+{r2 - r1:.0f} m)")

    seccion("5. COMPARACIÓN DE RUTAS")
    res = analisis.comparar_rutas(EXPERIMENTO)
    print(f"Mejora solo recorrido:      {res['mejora_recorrido']:.2f} %")
    print(f"Tiempo total actual:        {res['total_actual']:.2f} min")
    print(f"Tiempo total óptima:        {res['total_optima']:.2f} min")
    print(f"Mejora incluyendo esperas:  {res['mejora_total']:.2f} %")
    print("→ Supera el 20 %" if res["mejora_total"] >= 20 else "→ No alcanza el 20 %")

    seccion("6. CONTEO VEHICULAR")
    total = {n: d["autos"] + d["buses"] + d["motos"] for n, d in CONTEO.items()}
    motos = sum(d["motos"] for d in CONTEO.values())
    print("Total por nodo (30 min):", total)
    print(f"Motos lineales: {motos / sum(total.values()) * 100:.1f} % del flujo total")

    seccion("7. MACHINE LEARNING: ESPERA SEMAFÓRICA vs. FLUJO")
    modelo, m = prediccion.ajustar_modelo()
    print(f"espera(s) = {m['pendiente_s_por_veh']:.3f} · flujo + {m['intercepto_s']:.1f}   "
          f"(n = {m['n']})")
    print(f"R² = {m['r2']:.3f}  |  error medio Leave-One-Out = {m['mae_loo_s']:.1f} s")
    print("\nSensibilidad de la ruta N1 → N4 a la demanda (incluye esperas predichas):")
    for fila in prediccion.sensibilidad_demanda("N1", "N4"):
        print(f"  demanda ×{fila['factor']:<4} → {' → '.join(fila['camino'])}  "
              f"{fila['tiempo_min']:.2f} min")

    if generar_figuras:
        from src.figuras import generar_todas
        seccion("8. FIGURAS")
        for ruta in generar_todas("figuras"):
            print("Generada:", ruta)
        print("Generada:", prediccion.figura_regresion())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--sin-figuras", action="store_true", help="no generar las figuras")
    args = parser.parse_args()
    main(generar_figuras=not args.sin_figuras)
