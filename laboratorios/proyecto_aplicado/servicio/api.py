"""Predicción de vínculos de GrantMatch a partir de metadatos disponibles."""
import json
import os
import time
import uuid
from datetime import datetime
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

from modelado.pipeline_proyecto import agregar_features
from monitoreo.deriva import MonitorDeDeriva

CARPETA = Path(__file__).resolve().parent
RUTA = CARPETA / "modelo.joblib"
modelo = joblib.load(RUTA) if RUTA.is_file() else None
archivo_version = CARPETA / "modelo_version.txt"
version_modelo = archivo_version.read_text().strip() if archivo_version.exists() else None
RUTA_REGISTRO = Path(os.environ.get("RUTA_REGISTRO", str(CARPETA.parent / "monitoreo" / "predicciones.jsonl")))
RUTA_REFERENCIA = CARPETA.parent / "monitoreo" / "referencia_deriva.json"
monitor_deriva = (
    MonitorDeDeriva(json.loads(RUTA_REFERENCIA.read_text(encoding="utf-8")))
    if RUTA_REFERENCIA.is_file()
    else None
)


class Metricas:
    """Métricas operativas del servicio en memoria."""

    def __init__(self):
        self.latencias_ms = []
        self.codigos = []

    def registrar(self, latencia_ms, codigo):
        self.latencias_ms.append(latencia_ms)
        self.codigos.append(codigo)

    def resumen(self):
        return {
            "peticiones": len(self.codigos),
            "errores_validacion": sum(c == 422 for c in self.codigos),
            "errores_servidor": sum(c >= 500 for c in self.codigos),
            "latencia_p50_ms": round(float(np.percentile(self.latencias_ms, 50)), 2) if self.latencias_ms else None,
            "latencia_p95_ms": round(float(np.percentile(self.latencias_ms, 95)), 2) if self.latencias_ms else None,
        }


metricas = Metricas()
app = FastAPI(title="GrantMatch del laboratorio")


@app.middleware("http")
async def medir(request: Request, call_next):
    if request.url.path != "/predecir":
        return await call_next(request)
    inicio = time.perf_counter()
    respuesta = await call_next(request)
    latencia_ms = (time.perf_counter() - inicio) * 1000
    metricas.registrar(latencia_ms, respuesta.status_code)
    return respuesta


class Par(BaseModel):
    publication_year: int
    award_start_year: int | None = None
    authors_count: int = Field(ge=0)
    work_field_name: str | None = None
    award_field_name: str | None = None


@app.get("/salud")
def salud():
    return {"estado": "ok", "modelo_cargado": modelo is not None, "version_modelo": version_modelo}


@app.get("/metricas")
def ver_metricas():
    return metricas.resumen()


@app.get("/deriva")
def ver_deriva():
    if monitor_deriva is None:
        return {"pares_en_ventana": 0, "psi": {}, "alerta": False}
    return monitor_deriva.estado()


@app.post("/predecir")
def predecir(par: Par):
    if modelo is None:
        raise HTTPException(503, "Modelo pendiente de exportar")
    datos = pd.DataFrame([par.model_dump()])
    datos["award_start_year"] = pd.to_numeric(datos["award_start_year"])
    x = agregar_features(datos)
    p = float(modelo.predict_proba(x)[0, list(modelo.classes_).index(1)])
    id_prediccion = uuid.uuid4().hex
    registro = {
        "id_prediccion": id_prediccion,
        "momento": datetime.now().isoformat(),
        "version_modelo": version_modelo,
        **par.model_dump(mode="json"),
        "probabilidad_vinculo": p,
    }
    ruta = Path(RUTA_REGISTRO)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as archivo:
        archivo.write(json.dumps(registro) + "\n")
    if monitor_deriva is not None:
        monitor_deriva.registrar(x.iloc[0].to_dict())
    return {"id_prediccion": id_prediccion, "probabilidad_vinculo": p, "version_modelo": version_modelo}
