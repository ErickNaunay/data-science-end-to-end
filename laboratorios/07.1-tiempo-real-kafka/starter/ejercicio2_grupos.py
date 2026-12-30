"""Ejercicio 2: particiones, claves y grupos de consumidores.

    python3 ejercicio2_grupos.py

Cada corrida usa un topico nuevo. Al final dice OK o revisa por cada paso.
"""

import json
import time

from kafka import KafkaConsumer, KafkaProducer
from kafka.admin import KafkaAdminClient, NewTopic

SERVIDOR = "localhost:9092"
TOPICO = f"lecturas-{time.time():.0f}"
lecturas = [{"sensor": f"S{n % 5}", "orden": n // 5, "temperatura": 20 + n % 7} for n in range(60)]

# TODO 1: crea TOPICO con 3 particiones y replication_factor=1.
productor = KafkaProducer(
    bootstrap_servers=SERVIDOR,
    key_serializer=lambda clave: clave.encode() if clave else None,
    value_serializer=lambda valor: json.dumps(valor).encode(),
    acks="all",
    retries=5,
    retry_backoff_ms=500,
)

# TODO 2: publica las 60 lecturas. Las de un mismo sensor deben quedar en la
# misma particion. Termina con productor.flush().


# TODO 3: devuelve la lista de mensajes que lee un grupo, desde el primer
# evento, y confirma los offsets al terminar. Con consumer_timeout_ms=8000 el
# consumidor para solo.
def leer(grupo):
    return []


mantenimiento = leer("mantenimiento")
tablero = leer("tablero")
otra_vez = leer("tablero")
print("mantenimiento:", len(mantenimiento), " tablero:", len(tablero), " tablero otra vez:", len(otra_vez))

# TODO 4: el grupo mantenimiento tiene 8 consumidores conectados a este topico.
# Cuantos no hacen nada? Y si el grupo se atrasa, cual es el maximo de
# consumidores que ayudan?
sin_trabajo = None
maximo_util = None


# TODO 5: devuelve el lag total de un grupo: la suma, por particion, del ultimo
# offset menos el confirmado. Usa partitions_for_topic, end_offsets y committed.
def lag(grupo):
    return None


for n in range(9):
    productor.send(TOPICO, key="S1", value={"sensor": "S1", "orden": 100 + n, "temperatura": 21})
productor.flush()
time.sleep(2)
lag_tablero = lag("tablero")
print("Lag de tablero despues de 9 lecturas nuevas:", lag_tablero)


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


particiones = KafkaConsumer(bootstrap_servers=SERVIDOR).partitions_for_topic(TOPICO) or set()
por_sensor = {}
for m in mantenimiento:
    por_sensor.setdefault(m.value["sensor"], []).append((m.partition, m.value["orden"]))
comprobar(1, len(particiones) == 3)
comprobar(2, len(por_sensor) == 5 and all(len({p for p, _ in v}) == 1 and [o for _, o in v] == sorted(o for _, o in v) for v in por_sensor.values()))
comprobar(3, len(mantenimiento) == len(tablero) == 60 and otra_vez == [])
comprobar(4, sin_trabajo == 5 and maximo_util == 3)
comprobar(5, lag_tablero == 9)
