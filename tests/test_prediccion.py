"""Pruebas del módulo de machine learning. Ejecutar con:  python -m pytest -q"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

pytest.importorskip("sklearn")

from src import prediccion


def test_regresion_ajusta_bien_los_datos_de_campo():
    _, m = prediccion.ajustar_modelo()
    assert m["n"] == 5
    assert m["pendiente_s_por_veh"] > 0          # más flujo → más espera
    assert m["r2"] > 0.9
    assert m["mae_loo_s"] < 6                    # error medio fuera de muestra (s)


def test_espera_crece_con_la_demanda():
    modelo, _ = prediccion.ajustar_modelo()
    e1 = prediccion.esperas_por_nodo(modelo, 1.0)
    e2 = prediccion.esperas_por_nodo(modelo, 1.5)
    assert all(e2[n] > e1[n] for n in e1)


def test_prediccion_nunca_es_negativa():
    modelo, _ = prediccion.ajustar_modelo()
    assert prediccion.predecir_espera_seg(modelo, 0) >= 0


def test_ruta_optima_es_robusta_a_cambios_de_demanda():
    filas = prediccion.sensibilidad_demanda("N1", "N4")
    assert all(f["camino"] == ["N1", "N3", "N4"] for f in filas)
    tiempos = [f["tiempo_min"] for f in filas]
    assert tiempos == sorted(tiempos)            # más demanda → más tiempo total
