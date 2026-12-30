"""Simula la API de un sistema de bicicletas publicas. No la modifiques."""

import random


def consultar(fecha, version=1):
    """Viajes de una fecha. El 4 de mayo, la version 1 llego con un cambio que
    nadie aviso. La version 2 es la que el proveedor publico despues."""
    if random.random() < 0.3:
        raise ConnectionError("503: el servicio no esta disponible")
    azar = random.Random(fecha)
    viajes = []
    for n in range(80):
        segundos = int(min(5400, max(120, azar.gammavariate(3, 300))))
        viajes.append({
            "envio_id": f"{fecha}-{n}",
            "viaje_id": f"{fecha.replace('-', '')}{n:03d}",
            "inicio": f"{fecha}T{azar.randint(6, 22):02d}:{azar.randint(0, 59):02d}:00Z",
            "estacion": {"origen": azar.randint(1, 9), "destino": azar.randint(1, 9)},
            "usuario": {"tipo": azar.choice(["abonado", "abonado", "ocasional"])},
            "duracion": round(segundos / 60, 1) if fecha == "2026-05-04" and version == 1 else segundos,
        })
    return viajes + [dict(v, envio_id=v["envio_id"] + "-r") for v in viajes[::11]]
