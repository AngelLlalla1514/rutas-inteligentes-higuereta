"""Álgebra de Boole aplicada al sistema semafórico del Óvalo Higuereta.

Variables (Verde = 1, Rojo = 0):
    A: semáforo Norte-Sur (Av. Tomás Marsano)
    B: semáforo Este-Oeste (Av. Alfredo Benavides)
    C: semáforo de giro a la izquierda (Av. Benavides -> Av. Higuereta)
"""
from itertools import product


def conflicto_minterminos(a, b, c):
    """Forma canónica (suma de mintérminos) de las combinaciones con conflicto:
        Cnf = (¬A∧¬B∧C) ∨ (A∧¬B∧C) ∨ (A∧B∧¬C) ∨ (A∧B∧C)
    """
    return bool(
        (not a and not b and c)
        or (a and not b and c)
        or (a and b and not c)
        or (a and b and c)
    )


def conflicto_simplificado(a, b, c):
    """Expresión simplificada:  Cnf = (A∧B) ∨ (¬B∧C)

    Pasos (ley distributiva + ley del complemento + ley de identidad):
        (¬A∧¬B∧C) ∨ (A∧¬B∧C) = ¬B∧C∧(¬A∨A) = ¬B∧C∧1 = ¬B∧C
        (A∧B∧¬C) ∨ (A∧B∧C)  = A∧B∧(¬C∨C)  = A∧B∧1  = A∧B
    """
    return bool((a and b) or (not b and c))


CAUSAS = {
    (0, 0, 0): "Intersección detenida (transición)",
    (0, 0, 1): "Giro activo sin luz principal habilitada",
    (0, 1, 0): "Flujo E-O libre, giro cerrado",
    (0, 1, 1): "Giro izq. permitido con E-O",
    (1, 0, 0): "Flujo N-S libre, sin cruce",
    (1, 0, 1): "Giro activo sin E-O habilitado y cruzando N-S",
    (1, 1, 0): "Flujos cruzados N-S y E-O simultáneos",
    (1, 1, 1): "Triple conflicto: todos en verde",
}


def tabla_verdad():
    """Devuelve las 8 filas (A, B, C, ¿conflicto?, causa)."""
    filas = []
    for a, b, c in product((0, 1), repeat=3):
        filas.append((a, b, c, conflicto_simplificado(a, b, c), CAUSAS[(a, b, c)]))
    return filas


def verificar_equivalencia():
    """Comprueba que la forma simplificada coincide con la canónica en las 8 filas."""
    return all(
        conflicto_minterminos(a, b, c) == conflicto_simplificado(a, b, c)
        for a, b, c in product((0, 1), repeat=3)
    )
