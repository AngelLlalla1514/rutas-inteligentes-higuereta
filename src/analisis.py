"""Comparación de rutas: mejora porcentual con y sin espera semafórica."""


def tiempo_total_min(recorrido_min, espera_seg):
    """Tiempo total = recorrido (min) + espera semafórica (seg → min)."""
    return recorrido_min + espera_seg / 60.0


def mejora_porcentual(t_actual, t_optima):
    """Mejora = (T_actual − T_óptima) / T_actual × 100"""
    return (t_actual - t_optima) / t_actual * 100.0


def comparar_rutas(experimento):
    """Devuelve un diccionario con los tiempos y la mejora porcentual."""
    a, o = experimento["actual"], experimento["optima"]
    t_a = tiempo_total_min(a["recorrido_min"], a["espera_seg"])
    t_o = tiempo_total_min(o["recorrido_min"], o["espera_seg"])
    return {
        "mejora_recorrido": mejora_porcentual(a["recorrido_min"], o["recorrido_min"]),
        "total_actual": t_a,
        "total_optima": t_o,
        "mejora_total": mejora_porcentual(t_a, t_o),
    }
