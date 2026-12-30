"""Ejercicio 1, paso 6: varios consumidores en un mismo grupo.

    python3 ejercicio1_grupo.py 6
"""

import sys
import threading
import time

from kafka import KafkaConsumer

cantidad = int(sys.argv[1]) if len(sys.argv) > 1 else 6
grupo = f"prueba-{time.time():.0f}"
asignadas = {}


def consumir(numero):
    consumidor = KafkaConsumer("entregas", bootstrap_servers="localhost:9092", group_id=grupo, auto_offset_reset="earliest")
    limite = time.time() + 15
    while time.time() < limite:
        consumidor.poll(timeout_ms=500)
        asignadas[numero] = sorted(p.partition for p in consumidor.assignment())
    consumidor.close(autocommit=False)


hilos = [threading.Thread(target=consumir, args=(n,)) for n in range(1, cantidad + 1)]
for hilo in hilos:
    hilo.start()
time.sleep(13)
for numero, particiones in sorted(asignadas.items()):
    print(f"Consumidor {numero}: {particiones or 'sin particiones, no hace nada'}")
for hilo in hilos:
    hilo.join()
