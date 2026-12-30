"""Ejercicio 1, consumidor: cuenta eventos por ventana de 5 minutos.

    python3 ejercicio1_consumidor.py seguimiento

El argumento es el grupo de consumidores. Termina despues de 8 segundos sin
eventos nuevos.
"""

import json
import sys
from collections import Counter

from kafka import KafkaConsumer

GRUPO = sys.argv[1] if len(sys.argv) > 1 else "seguimiento"

consumidor = KafkaConsumer(
    "entregas",
    bootstrap_servers="localhost:9092",
    group_id=GRUPO,
    value_deserializer=lambda datos: json.loads(datos),
    # TODO 2: un grupo nuevo empieza por defecto en el final del topico y se
    # pierde lo anterior. Usa auto_offset_reset="earliest".
    # TODO 3: con el commit automatico, un evento puede quedar como leido antes
    # de procesarlo. Ponlo en False y llama a consumidor.commit() despues del
    # for, cuando todo esta contado.
    enable_auto_commit=True,
    consumer_timeout_ms=8000,
)


def minutos(hora):
    return int(hora[:2]) * 60 + int(hora[3:])


def ventana(hora):
    inicio = minutos(hora) // 5 * 5
    return f"{inicio // 60}:{inicio % 60:02d}"


vistos = set()
repetidos = 0
por_llegada = Counter()
por_evento = Counter()
tardios = []
reloj = 0  # la hora del evento mas reciente que ha llegado

# Las particiones se leen por separado. Aqui se ordenan por hora de llegada.
for mensaje in sorted(consumidor, key=lambda m: (m.timestamp, m.value["envio_id"])):
    evento = mensaje.value

    # TODO 4: Kafka entrega cada evento al menos una vez, y el productor pudo
    # enviarlo dos veces. envio_id cambia en cada intento: arma la clave con lo
    # que identifica al hecho, el pedido y su estado.
    clave = evento["envio_id"]
    if clave in vistos:
        repetidos += 1
    else:
        vistos.add(clave)
        ocurrio = evento["ocurrio"]
        reloj = max(reloj, minutos(ocurrio))
        por_llegada[ventana(f"{reloj // 60}:{reloj % 60:02d}")] += 1

        # TODO 5: cuenta el evento en la ventana en que ocurrio. Si llega mas
        # de 10 minutos despues que el reloj, no lo cuentes: agregalo a tardios
        # para corregir el resultado aparte.
        por_evento[ventana(f"{reloj // 60}:{reloj % 60:02d}")] += 1
print("Grupo:", GRUPO, " particiones:", sorted(p.partition for p in consumidor.assignment()))
print("Eventos distintos:", len(vistos), " repetidos:", repetidos)
print("Por hora de llegada: ", dict(sorted(por_llegada.items())))
print("Por hora del evento: ", dict(sorted(por_evento.items())))
print("Tardios:", [(e["pedido"], e["estado"], e["ocurrio"]) for e in tardios])
for particion, final in sorted(consumidor.end_offsets(consumidor.assignment()).items()):
    print(f"Particion {particion.partition}: leido hasta {consumidor.committed(particion)}, ultimo {final}, lag {final - (consumidor.committed(particion) or 0)}")
consumidor.close()
