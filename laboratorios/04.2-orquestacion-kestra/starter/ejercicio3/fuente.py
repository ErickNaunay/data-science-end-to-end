"""Simula la API de inventario de una bodega. No la modifiques."""

import random


class ErrorFuente(Exception):
    pass


def consultar(fecha):
    """Conteo de una fecha (AAAA-MM-DD). Falla 3 de cada 10 veces."""
    if random.random() < 0.3:
        raise ErrorFuente("503: el servicio no esta disponible. Suele volver en segundos.")
    azar = random.Random(fecha)
    return [(fecha, articulo, azar.randint(100, 900)) for articulo in ("cajas", "sacos", "palets")]
