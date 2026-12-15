"""Datos del estudio de campo y del modelo (Óvalo Higuereta, Santiago de Surco, Lima).

Todos los valores provienen del informe técnico: coordenadas GPS de los nodos,
tiempos de viaje entre intersecciones, vectores de los tramos, conteo vehicular
y resultados de la encuesta de validación.
"""

# --- Nodos (intersecciones) -------------------------------------------------
NODOS = {
    "N1": {"nombre": "Óvalo Higuereta", "lat": -12.1292, "lon": -77.0096},
    "N2": {"nombre": "Av. Benavides – Av. Ayacucho", "lat": -12.1285, "lon": -77.0055},
    "N3": {"nombre": "Av. Benavides – Av. Higuereta", "lat": -12.1302, "lon": -77.0072},
    "N4": {"nombre": "Av. Benavides – Av. Velasco Astete", "lat": -12.1280, "lon": -77.0031},
    "N5": {"nombre": "Av. Ayacucho – Av. Primavera", "lat": -12.1270, "lon": -77.0040},
}

# --- Aristas (tramos viales) con peso = tiempo de viaje en minutos ----------
ARISTAS = [
    ("N1", "N2", 2.5),
    ("N2", "N4", 3.5),
    ("N3", "N4", 2.0),
    ("N1", "N3", 3.0),
    ("N2", "N5", 4.0),
    ("N4", "N5", 2.5),
]

# Posiciones esquemáticas para dibujar el grafo (mismas coordenadas del informe).
POS_GRAFO = {"N1": (0, 0), "N2": (3, 1), "N3": (-1, -2), "N4": (6, -1), "N5": (5, 2)}

# --- Vectores de los tramos (metros, N1 = origen) ---------------------------
VECTORES = {
    "v1": ("N1", "N2", (450, 80)),
    "v2": ("N2", "N4", (350, -130)),
    "v3": ("N1", "N3", (-120, -220)),
    "v4": ("N3", "N4", (920, 170)),
    "v5": ("N2", "N5", (200, 160)),
}

# --- Conteo vehicular (30 min en hora punta): autos, buses/micros, motos ----
CONTEO = {
    "N1": {"autos": 320, "buses": 45, "motos": 80, "espera_seg": 45},
    "N2": {"autos": 180, "buses": 30, "motos": 40, "espera_seg": 30},
    "N3": {"autos": 210, "buses": 35, "motos": 50, "espera_seg": 35},
    "N4": {"autos": 250, "buses": 40, "motos": 60, "espera_seg": 40},
    "N5": {"autos": 140, "buses": 22, "motos": 30, "espera_seg": 20},
}

# --- Experimento (miércoles 7:30–8:00 a.m.) ---------------------------------
# Tiempo de recorrido (min) y espera semafórica medida (seg) en cada situación.
EXPERIMENTO = {
    "actual": {"ruta": ["N1", "N2", "N4"], "recorrido_min": 6.0, "espera_seg": 45},
    "optima": {"ruta": ["N1", "N3", "N4"], "recorrido_min": 5.0, "espera_seg": 20},
}

# --- Encuesta de validación (10 personas): (Sí, No, Tal vez) ----------------
ENCUESTA = {
    1: ("Ruta alternativa viable", (8, 1, 1)),
    2: ("Tiempo ahorrado justifica el cambio", (7, 2, 1)),
    3: ("Usaría una app de rutas", (9, 1, 0)),
    4: ("Mejor semafórica reduciría congestión", (10, 0, 0)),
    5: ("Recomendaría la ruta", (8, 1, 1)),
}
