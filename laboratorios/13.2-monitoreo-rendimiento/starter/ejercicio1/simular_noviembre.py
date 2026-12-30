"""python simular_noviembre.py     manda los viajes de noviembre al servicio. No lo modifiques.

El servicio deja peticiones.jsonl y predicciones.jsonl. Contabilidad deja cobros.csv:
la tarifa real de cada viaje, en el orden en que la confirma. Un viaje largo se cobra
a una empresa y tarda hasta 10 dias.
"""

import os

import numpy as np
import pandas as pd
from fastapi.testclient import TestClient

for ruta in ["predicciones.jsonl", "peticiones.jsonl", "cobros.csv"]:
    if os.path.exists(ruta):
        os.remove(ruta)

import servicio

cliente = TestClient(servicio.app)
azar = np.random.default_rng(42)
viajes = pd.read_csv("viajes_noviembre.csv")
cobros = []
for viaje in viajes.to_dict("records"):
    tarifa_real = viaje.pop("tarifa_real")
    respuesta = cliente.post("/predecir", json={campo: valor for campo, valor in viaje.items() if not pd.isna(valor)}).json()
    demora = int(azar.integers(4, 11)) if (viaje["distancia_km"] or 0) > 8 else int(azar.integers(0, 2))
    confirmado = pd.Timestamp(viaje["fecha_hora_inicio"]).normalize() + pd.Timedelta(days=demora)
    cobros.append({"id_prediccion": respuesta["id_prediccion"], "tarifa_real": tarifa_real, "fecha_confirmacion": confirmado.date()})
for _ in range(25):  # una version vieja de la app no manda la zona de destino
    cliente.post("/predecir", json={"zona_origen": "Midtown"})
pd.DataFrame(cobros).sort_values(["fecha_confirmacion", "id_prediccion"]).to_csv("cobros.csv", index=False)
print(f"{len(viajes)} viajes simulados y 25 peticiones sin destino")
