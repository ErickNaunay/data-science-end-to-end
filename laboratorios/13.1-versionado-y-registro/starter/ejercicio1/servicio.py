"""Servicio de tarifas con el modelo del registro.

    uvicorn servicio:app --port 8000
    uvicorn servicio:app --port 8001      otra replica del mismo servicio

Lee el alias "champion" al arrancar. Si el alias cambia, el servicio sigue con la
version que ya cargo hasta que se reinicia.
"""

from datetime import datetime

import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI
from mlflow import MlflowClient
from pydantic import BaseModel, Field

from features_taxis import agregar_features
from preparacion_taxis import CATEGORICAS, NUMERICAS, YA_LISTAS

NOMBRE = "tarifa-servicio"
version = MlflowClient().get_model_version_by_alias(NOMBRE, "champion").version
modelo = mlflow.sklearn.load_model(f"models:/{NOMBRE}/{version}")
app = FastAPI(title="Tarifa estimada")


class Viaje(BaseModel):
    fecha_hora_inicio: datetime
    zona_origen: str
    zona_destino: str
    distancia_km: float | None = Field(default=None, gt=0, le=200)
    pasajeros: float | None = Field(default=None, ge=0, le=8)
    metodo_pago: str | None = None


@app.get("/salud")
def salud():
    return {"estado": "ok", "version_modelo": version}


@app.post("/predecir")
def predecir(viaje: Viaje):
    fila = agregar_features(pd.DataFrame([viaje.model_dump()]))
    tarifa = float(modelo.predict(fila[NUMERICAS + YA_LISTAS + CATEGORICAS])[0])
    # TODO 5: agrega "version_modelo" a la respuesta.
    return {"tarifa_estimada": round(tarifa, 2)}
