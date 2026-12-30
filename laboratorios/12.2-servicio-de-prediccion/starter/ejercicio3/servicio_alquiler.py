"""Servicio que estima el alquiler de un departamento. El contrato y la prediccion ya
estan. Falta que resista un modelo que no carga y que deje registro.

    python entrenar_alquiler.py
    uvicorn servicio_alquiler:app --port 8000
"""

import json
import os
import uuid
from datetime import datetime, timezone

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

RUTA_MODELO = os.environ.get("RUTA_MODELO", "modelo_alquiler.joblib")
RUTA_REGISTRO = os.environ.get("RUTA_REGISTRO", "registro.jsonl")
DOLARES_POR_M2 = 7.0


def cargar_modelo(ruta):
    # TODO 1: si el archivo no existe o esta danado, devuelve None en lugar de
    # dejar que el servicio se caiga al arrancar.
    return joblib.load(ruta)


modelo = cargar_modelo(RUTA_MODELO)
app = FastAPI(title="Alquiler estimado")


class Departamento(BaseModel):
    barrio: str
    area_m2: float = Field(gt=10, le=500)
    habitaciones: int = Field(ge=1, le=10)
    antiguedad: int = Field(ge=0, le=100)
    amoblado: int = Field(ge=0, le=1)


@app.get("/salud")
def salud():
    # TODO 2: el estado es "ok" con modelo y "respaldo" sin modelo.
    return {"estado": "ok"}


@app.post("/estimar")
def estimar(departamento: Departamento):
    # TODO 3: sin modelo, estima DOLARES_POR_M2 por el area y deja origen en "respaldo".
    alquiler, origen = float(modelo.predict(pd.DataFrame([departamento.model_dump()]))[0]), "modelo"
    respuesta = {"id_prediccion": str(uuid.uuid4()), "alquiler_estimado": round(alquiler, 2), "origen": origen}
    # TODO 4: agrega una linea JSON a RUTA_REGISTRO con fecha, entrada y la respuesta.
    return respuesta
