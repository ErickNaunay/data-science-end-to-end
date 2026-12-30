"""Servicio de tarifas que mide cada peticion y registra cada prediccion.

    python entrenar.py
    uvicorn servicio:app --port 8000
"""

import json
import time
import uuid
from datetime import datetime

import joblib
import pandas as pd
from fastapi import FastAPI, Request
from pydantic import BaseModel, Field

from features_taxis import agregar_features
from preparacion_taxis import CATEGORICAS, NUMERICAS, YA_LISTAS

RUTA_PETICIONES, RUTA_PREDICCIONES = "peticiones.jsonl", "predicciones.jsonl"
modelo = joblib.load("modelo_tarifa.joblib")
app = FastAPI(title="Tarifa estimada")


def anotar(ruta, fila):
    with open(ruta, "a") as archivo:
        archivo.write(json.dumps(fila) + "\n")


@app.middleware("http")
async def medir(request: Request, call_next):
    """Corre en cada peticion. Lo que esta antes de call_next pasa antes de predecir."""
    inicio = time.perf_counter()
    respuesta = await call_next(request)
    # TODO 1: calcula la latencia en milisegundos con time.perf_counter() - inicio.
    latencia_ms = 0.0
    anotar(RUTA_PETICIONES, {"codigo": respuesta.status_code, "latencia_ms": round(latencia_ms, 2)})
    return respuesta


class Viaje(BaseModel):
    fecha_hora_inicio: datetime
    zona_origen: str
    zona_destino: str
    distancia_km: float | None = Field(default=None, gt=0, le=200)
    pasajeros: float | None = Field(default=None, ge=0, le=8)
    metodo_pago: str | None = None


@app.post("/predecir")
def predecir(viaje: Viaje):
    fila = agregar_features(pd.DataFrame([viaje.model_dump()]))
    tarifa = round(float(modelo.predict(fila[NUMERICAS + YA_LISTAS + CATEGORICAS])[0]), 2)
    id_prediccion = uuid.uuid4().hex
    entrada = viaje.model_dump(mode="json")
    anotar(RUTA_PREDICCIONES, {"id_prediccion": id_prediccion, **entrada, "tarifa_fija": int(fila["es_tarifa_fija"].iloc[0]), "tarifa_estimada": tarifa})
    return {"id_prediccion": id_prediccion, "tarifa_estimada": tarifa}
