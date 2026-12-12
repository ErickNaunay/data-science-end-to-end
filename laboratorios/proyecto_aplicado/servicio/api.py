"""Predicción de vínculos de GrantMatch a partir de metadatos disponibles."""
from pathlib import Path

import joblib
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from modelado.pipeline_proyecto import agregar_features

CARPETA = Path(__file__).resolve().parent
RUTA = CARPETA / "modelo.joblib"
modelo = joblib.load(RUTA) if RUTA.is_file() else None
archivo_version = CARPETA / "modelo_version.txt"
version_modelo = archivo_version.read_text().strip() if archivo_version.exists() else None
app = FastAPI(title="GrantMatch del laboratorio")


class Par(BaseModel):
    publication_year: int
    award_start_year: int | None = None
    authors_count: int = Field(ge=0)
    work_field_name: str | None = None
    award_field_name: str | None = None


@app.get("/salud")
def salud():
    return {"estado": "ok", "modelo_cargado": modelo is not None, "version_modelo": version_modelo}


@app.post("/predecir")
def predecir(par: Par):
    if modelo is None:
        raise HTTPException(503, "Modelo pendiente de exportar")
    datos = pd.DataFrame([par.model_dump()])
    datos["award_start_year"] = pd.to_numeric(datos["award_start_year"])
    x = agregar_features(datos)
    p = float(modelo.predict_proba(x)[0, list(modelo.classes_).index(1)])
    return {"probabilidad_vinculo": p, "version_modelo": version_modelo}
