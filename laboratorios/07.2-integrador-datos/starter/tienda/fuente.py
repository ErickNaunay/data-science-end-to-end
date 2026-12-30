"""Simula la API de ventas de una tienda. No la modifiques."""

import random


def consultar(fecha):
    if random.random() < 0.3:
        raise ConnectionError("503: el servicio no esta disponible")
    azar = random.Random(fecha)
    ventas = [
        {
            "envio_id": f"{fecha}-{n}",
            "venta_id": f"{fecha.replace('-', '')}{n:03d}",
            "cliente": {"id": azar.randint(1, 12)},
            "producto": azar.choice(["cafe", "te", "pan", "queso"]),
            "unidades": azar.randint(1, 6),
            "precio_usd": round(azar.uniform(1, 12), 2),
        }
        for n in range(40)
    ]
    # El productor repite algunos envios con otro envio_id.
    return ventas + [dict(v, envio_id=v["envio_id"] + "-r") for v in ventas[::13]]
