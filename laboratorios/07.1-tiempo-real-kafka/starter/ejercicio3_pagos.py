"""Ejercicio 3: pagos repetidos y eventos que llegan tarde.

    python3 ejercicio3_pagos.py

Publica pagos.jsonl en un topico nuevo, lo consume y calcula el monto por
ventanas de 10 minutos. Al final dice OK o revisa por cada paso.
"""

import json
import time
from collections import defaultdict

from kafka import KafkaConsumer, KafkaProducer

SERVIDOR = "localhost:9092"
TOPICO = f"pagos-{time.time():.0f}"
TOLERANCIA = 15  # minutos

productor = KafkaProducer(
    bootstrap_servers=SERVIDOR, value_serializer=lambda v: json.dumps(v).encode(), retries=5, retry_backoff_ms=500
)
originales = [json.loads(linea) for linea in open("pagos.jsonl")]
for pago in originales:
    productor.send(TOPICO, value=pago)
    productor.flush()

consumidor = KafkaConsumer(
    TOPICO, bootstrap_servers=SERVIDOR, group_id="contabilidad", auto_offset_reset="earliest",
    enable_auto_commit=False, value_deserializer=json.loads, consumer_timeout_ms=8000,
)


def minutos(hora):
    return int(hora[:2]) * 60 + int(hora[3:])


# TODO 2: devuelve el inicio de la ventana de 10 minutos de una hora, como
# texto. "14:27" pertenece a "14:20".
def ventana(hora):
    return hora


vistos = set()
repetidos = 0
monto_por_ventana = defaultdict(float)
tardios = []
reloj = 0

for mensaje in consumidor:
    pago = mensaje.value
    # TODO 1: descarta los pagos repetidos y cuentalos en repetidos.
    # TODO 3: suma el monto en la ventana en que ocurrio el pago.
    # TODO 4: reloj es la hora del pago mas reciente. Si un pago ocurrio mas de
    # TOLERANCIA minutos antes, no lo sumes: agregalo a tardios.
    # TODO 5: confirma el offset despues de procesar cada pago.

print("Repetidos:", repetidos)
print("Monto por ventana:", {v: round(m, 2) for v, m in sorted(monto_por_ventana.items())})
print("Tardios:", tardios)


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


unicos = {p["orden_id"]: p for p in originales}
fuera = {p["orden_id"] for p in tardios}
esperado = defaultdict(float)
for p in unicos.values():
    if p["orden_id"] not in fuera:
        esperado[p["ocurrio"][:4] + "0"] += p["monto"]
comprobar(1, repetidos == len(originales) - len(unicos))
comprobar(2, ventana("14:27") == "14:20" and ventana("15:00") == "15:00")
comprobar(3, len(monto_por_ventana) == 4 and all(abs(monto_por_ventana[v] - m) < 0.01 for v, m in esperado.items()))
comprobar(4, len(tardios) == 2)
asignadas = consumidor.assignment()
comprobar(5, bool(asignadas) and all(consumidor.committed(p) == f for p, f in consumidor.end_offsets(asignadas).items()))
