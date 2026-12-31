"""Servicio que estima la tarifa de un viaje antes de que empiece.

    python entrenar.py
    uvicorn servicio:app --port 8000

La documentacion queda en http://localhost:8000/docs
"""

import hashlib
import json
import os
import uuid
from datetime import datetime, timezone
from typing import Literal

import joblib
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel, Field

from features_taxis import agregar_features
from preparacion_taxis import CATEGORICAS, NUMERICAS, YA_LISTAS

RUTA_MODELO = os.environ.get("RUTA_MODELO", "modelo_tarifa.joblib")
RUTA_REGISTRO = os.environ.get("RUTA_REGISTRO", "predicciones.jsonl")
DISTANCIA_MEDIANA = 6.93


def cargar_modelo(ruta):
    """El modelo se carga una vez, al arrancar. Si no se puede, el servicio arranca igual."""
    try:
        with open(ruta, "rb") as archivo:
            version = hashlib.md5(archivo.read()).hexdigest()[:12]
        return joblib.load(ruta), version
    except Exception as error:
        print(f"No se pudo cargar {ruta}: {error}")
        return None, None


modelo, version_modelo = cargar_modelo(RUTA_MODELO)
app = FastAPI(title="Tarifa estimada")


class Viaje(BaseModel):
    """Contrato: lo que la app tiene que mandar."""

    fecha_hora_inicio: datetime
    zona_origen: str
    zona_destino: str
    # TODO 1: una distancia negativa o de 5000 km no tiene sentido. Limita el valor
    # con Field(default=None, gt=0, le=200).
    distancia_km: float | None = None
    pasajeros: float | None = Field(default=None, ge=0, le=8)
    # Los dos metodos de pago de los datos. Cualquier otro valor responde 422.
    metodo_pago: Literal["tarjeta", "efectivo"] | None = None


def estimar(viaje):
    """Devuelve la tarifa y de donde salio: "modelo" o "respaldo"."""
    if modelo is None:
        # TODO 2: usa la formula anterior de la app, 5 dolares mas 2.4 por km. Si
        # falta la distancia, usa DISTANCIA_MEDIANA.
        return 0.0, "respaldo"
    # TODO 3: arma un DataFrame de una fila con viaje.model_dump(), pasalo por
    # agregar_features y predice con las mismas columnas del entrenamiento.
    return 20.0, "modelo"


def registrar(prediccion):
    """Una linea por prediccion. Con el id se une despues con la tarifa real."""
    with open(RUTA_REGISTRO, "a") as archivo:
        archivo.write(json.dumps(prediccion, default=str) + "\n")


@app.get("/salud")
def salud():
    return {"estado": "ok" if modelo is not None else "respaldo", "version_modelo": version_modelo}


@app.post("/predecir")
def predecir(viaje: Viaje):
    tarifa, origen = estimar(viaje)
    respuesta = {"id_prediccion": str(uuid.uuid4()), "tarifa_estimada": round(tarifa, 2), "origen": origen, "version_modelo": version_modelo}
    # TODO 4: registra la respuesta junto con la fecha y lo que llego:
    # {"fecha": datetime.now(timezone.utc), "entrada": viaje.model_dump(), **respuesta}
    return respuesta
