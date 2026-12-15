"""Pruebas del modelo. Ejecutar con:  python -m pytest -q"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from src import analisis, boole, vectores
from src.datos import ARISTAS, EXPERIMENTO, NODOS
from src.dijkstra import construir_grafo, dijkstra, grados, reconstruir_camino


@pytest.fixture
def grafo():
    return construir_grafo(ARISTAS)


def test_lema_del_apreton_de_manos(grafo):
    assert sum(grados(grafo).values()) == 2 * len(ARISTAS)


def test_dijkstra_ruta_optima(grafo):
    dist, pred, _ = dijkstra(grafo, "N1")
    assert dist["N4"] == pytest.approx(5.0)
    assert reconstruir_camino(pred, "N1", "N4") == ["N1", "N3", "N4"]
    assert dist["N5"] == pytest.approx(6.5)


def test_dijkstra_coincide_con_networkx(grafo):
    nx = pytest.importorskip("networkx")
    g = nx.Graph()
    g.add_weighted_edges_from(ARISTAS)
    esperado = nx.single_source_dijkstra_path_length(g, "N1")
    dist, _, _ = dijkstra(grafo, "N1")
    for nodo in NODOS:
        assert dist[nodo] == pytest.approx(esperado[nodo])


def test_boole_forma_simplificada_equivale_a_la_canonica():
    assert boole.verificar_equivalencia()
    assert len(boole.tabla_verdad()) == 8


def test_vectores():
    assert vectores.magnitud((450, 80)) == pytest.approx(457.1, abs=0.1)
    assert vectores.angulo_entre((450, 80), (-120, -220)) == pytest.approx(128.7, abs=0.1)
    assert vectores.proyeccion_escalar((350, -130), (450, 80)) == pytest.approx(0.704, abs=0.001)
    _, _, punto = vectores.interseccion_rectas((0, 0), (800, -50), (-120, -220), (920, 170))
    assert punto == pytest.approx((800, -50))


def test_rectas_paralelas_no_se_cortan():
    assert vectores.interseccion_rectas((0, 0), (1, 1), (0, 1), (2, 2)) is None


def test_mejora_porcentual():
    res = analisis.comparar_rutas(EXPERIMENTO)
    assert res["mejora_recorrido"] == pytest.approx(16.67, abs=0.01)
    assert res["mejora_total"] == pytest.approx(20.99, abs=0.01)
    assert math.isclose(res["total_actual"], 6.75)


def test_app_streamlit_se_ejecuta_sin_errores():
    pytest.importorskip("streamlit")
    from streamlit.testing.v1 import AppTest

    ruta = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
    at = AppTest.from_file(ruta, default_timeout=30).run()
    assert not at.exception
    assert at.metric[0].value == "5 min"          # tiempo mínimo N1 → N4
    # Si N3–N4 se vuelve muy lento, la ruta óptima pasa a ser la de N2
    at.slider(key="w_N3_N4").set_value(10.0).run()
    assert not at.exception
    assert at.metric[0].value == "6 min"


def test_mapa_folium_contiene_nodos_y_ruta():
    folium = pytest.importorskip("folium")
    from src.dijkstra import construir_grafo, dijkstra, reconstruir_camino
    from src.mapa import crear_mapa

    dist, pred, _ = dijkstra(construir_grafo(ARISTAS), "N1")
    camino = reconstruir_camino(pred, "N1", "N4")
    for estilo in ("Claro", "Oscuro", "Satélite"):
        html = crear_mapa(ARISTAS, camino, "N1", "N4", dist, estilo).get_root().render()
        assert "Óvalo Higuereta" in html and "ruta óptima" in html
