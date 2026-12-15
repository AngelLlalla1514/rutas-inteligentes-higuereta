"""Algoritmo de Dijkstra con cola de prioridad (heap) y registro de iteraciones."""
import heapq
import math


def construir_grafo(aristas):
    """Convierte una lista de aristas (u, v, peso) en un grafo no dirigido
    representado como diccionario de adyacencia: {u: {v: peso}}."""
    grafo = {}
    for u, v, peso in aristas:
        grafo.setdefault(u, {})[v] = peso
        grafo.setdefault(v, {})[u] = peso
    return grafo


def dijkstra(grafo, origen):
    """Calcula el tiempo mínimo desde `origen` hasta todos los demás nodos.

    Devuelve:
        dist:   {nodo: distancia mínima}
        pred:   {nodo: predecesor en el camino óptimo}
        pasos:  lista de (nodo_visitado, copia de dist) después de cada iteración,
                para reproducir la tabla de iteraciones del informe.
    Complejidad: O((V + E) log V).
    """
    dist = {nodo: math.inf for nodo in grafo}
    pred = {nodo: None for nodo in grafo}
    dist[origen] = 0.0
    visitados = set()
    cola = [(0.0, origen)]
    pasos = []

    while cola:
        d_u, u = heapq.heappop(cola)
        if u in visitados:
            continue  # entrada obsoleta de la cola
        visitados.add(u)
        for v, peso in grafo[u].items():
            if d_u + peso < dist[v]:
                dist[v] = d_u + peso
                pred[v] = u
                heapq.heappush(cola, (dist[v], v))
        pasos.append((u, dict(dist)))

    return dist, pred, pasos


def reconstruir_camino(pred, origen, destino):
    """Reconstruye el camino óptimo con backtracking desde el destino."""
    camino = []
    nodo = destino
    while nodo is not None:
        camino.append(nodo)
        nodo = pred[nodo]
    camino.reverse()
    if camino[0] != origen:
        raise ValueError(f"No existe camino de {origen} a {destino}")
    return camino


def grados(grafo):
    """Grado de cada nodo (número de aristas incidentes)."""
    return {nodo: len(vecinos) for nodo, vecinos in grafo.items()}


def matriz_adyacencia(grafo, nodos):
    """Matriz de adyacencia ponderada (math.inf = sin conexión directa)."""
    n = len(nodos)
    matriz = [[math.inf] * n for _ in range(n)]
    for i, u in enumerate(nodos):
        matriz[i][i] = 0.0
        for v, peso in grafo[u].items():
            matriz[i][nodos.index(v)] = peso
    return matriz
