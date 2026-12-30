"""Ejercicio 1, productor: eventos de entregas en el topico entregas.

    python3 ejercicio1_productor.py

Crea el topico con 4 particiones la primera vez. Cada corrida publica los
mismos 26 eventos.
"""

import json

from kafka import KafkaProducer
from kafka.admin import KafkaAdminClient, NewTopic
from kafka.errors import TopicAlreadyExistsError

SERVIDOR = "localhost:9092"
ESTADOS = ["recibido", "empacado", "en camino", "entregado"]

admin = KafkaAdminClient(bootstrap_servers=SERVIDOR)
try:
    admin.create_topics([NewTopic("entregas", num_partitions=4, replication_factor=1)])
except TopicAlreadyExistsError:
    pass

# Seis pedidos con cuatro estados cada uno. envio_id cambia en cada intento.
eventos = []
for paso, estado in enumerate(ESTADOS):
    for n in range(1, 7):
        eventos.append({"pedido": f"P{n}", "estado": estado, "ocurrio": f"10:{paso * 4 + n // 3:02d}"})
# El productor no recibio respuesta y envio dos eventos otra vez.
eventos.insert(9, dict(eventos[7]))
eventos.insert(16, dict(eventos[13]))
# Un evento de las 10:02 llego de ultimo, por un problema de red.
eventos.append(eventos.pop(5))

productor = KafkaProducer(
    bootstrap_servers=SERVIDOR,
    key_serializer=lambda clave: clave.encode() if clave else None,
    value_serializer=lambda evento: json.dumps(evento).encode(),
    acks="all",
    retries=5,
    retry_backoff_ms=500,
)
for numero, evento in enumerate(eventos):
    evento["envio_id"] = f"E{numero:02d}"
    # TODO 1: sin clave, los eventos de un pedido caen en particiones
    # distintas y se pueden leer en desorden. Agrega key=evento["pedido"].
    destino = productor.send("entregas", value=evento).get(timeout=10)
    print(f"{evento['pedido']} {evento['estado']:10s} ocurrio {evento['ocurrio']} -> particion {destino.partition}, offset {destino.offset}")
productor.close()
