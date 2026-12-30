"""Simula la API de ventas de una tienda. No la modifiques."""

import random


class ErrorFuente(Exception):
    pass


def comprobar_acceso(clave):
    if clave != "tienda":
        raise ErrorFuente("401: la clave no es valida. Repetir la llamada no lo arregla.")


def consultar(fecha):
    """Ventas de una fecha (AAAA-MM-DD). Falla la mitad de las veces."""
    if random.random() < 0.5:
        raise ErrorFuente("503: el servicio no esta disponible. Suele volver en segundos.")
    azar = random.Random(fecha)
    return [(fecha, producto, azar.randint(10, 90)) for producto in ("cafe", "te", "pan", "queso", "leche")]
