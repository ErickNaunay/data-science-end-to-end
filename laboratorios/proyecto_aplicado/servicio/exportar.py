"""Desde proyecto_aplicado, ejecutar python -m servicio.exportar con el MLflow del curso."""
from pathlib import Path

import joblib
import mlflow.sklearn
import pandas as pd

CARPETA = Path(__file__).resolve().parent


def exportar():
    tabla = pd.read_csv(CARPETA.parent / "modelado" / "corridas_proyecto.csv")
    ganador = tabla.sort_values("metrics.ap_val", ascending=False).iloc[0]
    modelo = mlflow.sklearn.load_model(f"runs:/{ganador.run_id}/modelo")
    joblib.dump(modelo, CARPETA / "modelo.joblib")
    print("Modelo exportado desde la corrida", ganador.run_id)


if __name__ == "__main__":
    exportar()
