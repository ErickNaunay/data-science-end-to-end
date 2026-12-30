"""Servicio que decide, en el momento del pago, si va a revision.

    python entrenar_fraude.py
    uvicorn servicio_fraude:app --port 8000
"""

import os
from datetime import datetime
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

from preparacion_pagos import agregar_features, columnas

RUTA_MODELO = os.environ.get("RUTA_MODELO", "modelo_fraude.joblib")
UMBRAL = 0.10

modelo = joblib.load(RUTA_MODELO) if os.path.exists(RUTA_MODELO) else None
app = FastAPI(title="Evaluacion de pagos")


class Pago(BaseModel):
    # TODO 1: agrega los campos que faltan, todos obligatorios: fecha_hora
    # (datetime), distancia_km, tarjeta_nueva (0 o 1), intentos_fallidos y
    # viajes_previos (enteros).
    # TODO 2: el monto y la distancia son mayores a 0, los dos conteos no son
    # negativos, y metodo solo puede ser "app", "tarjeta" o "efectivo_registrado".
    metodo: str
    monto: float


@app.get("/salud")
def salud():
    return {"modelo_cargado": modelo is not None}


@app.post("/evaluar_pago")
def evaluar_pago(pago: Pago):
    # TODO 3: calcula la probabilidad de la clase 1 y conviertela a float.
    # TODO 4: revisar es True si la probabilidad alcanza UMBRAL.
    probabilidad = 0.0
    revisar = None
    return {"probabilidad_fraude": round(probabilidad, 4), "revisar": revisar}
