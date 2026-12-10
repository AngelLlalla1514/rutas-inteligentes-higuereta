"""Geometría analítica en R²: operaciones vectoriales usadas en el informe."""
import math


def magnitud(v):
    """|v| = √(vx² + vy²)"""
    return math.hypot(v[0], v[1])


def producto_punto(u, v):
    """u · v = ux·vx + uy·vy"""
    return u[0] * v[0] + u[1] * v[1]


def angulo_con_eje_x(v):
    """Ángulo (grados) del vector con el eje X, en (-180°, 180°]."""
    return math.degrees(math.atan2(v[1], v[0]))


def angulo_entre(u, v):
    """θ = arccos(u·v / (|u||v|)) en grados."""
    return math.degrees(math.acos(producto_punto(u, v) / (magnitud(u) * magnitud(v))))


def proyeccion_escalar(v, u):
    """Escalar k tal que proy_u(v) = k·u, con k = (u·v) / |u|²."""
    return producto_punto(u, v) / magnitud(u) ** 2


def interseccion_rectas(p1, d1, p2, d2):
    """Intersección de (x,y) = p1 + t·d1 con (x,y) = p2 + s·d2 (regla de Cramer).

    Devuelve (t, s, punto) o None si las rectas son paralelas.
    Sistema:  t·d1 − s·d2 = p2 − p1
    """
    det = d1[0] * (-d2[1]) - (-d2[0]) * d1[1]
    if abs(det) < 1e-12:
        return None
    rx, ry = p2[0] - p1[0], p2[1] - p1[1]
    t = (rx * (-d2[1]) - (-d2[0]) * ry) / det
    s = (d1[0] * ry - d1[1] * rx) / det
    punto = (p1[0] + t * d1[0], p1[1] + t * d1[1])
    return t, s, punto
