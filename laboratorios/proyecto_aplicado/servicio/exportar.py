"""Empaqueta el modelo y el número de la misma versión del registro local."""
from pathlib import Path
import joblib
import mlflow.sklearn
from mlflow import MlflowClient
from servicio.registrar_modelo import NOMBRE


def exportar():
    destino = Path(__file__).resolve().parent
    version = MlflowClient().get_model_version_by_alias(NOMBRE, "produccion")
    modelo = mlflow.sklearn.load_model(f"models:/{NOMBRE}/{version.version}")
    joblib.dump(modelo, destino / "modelo.joblib")
    (destino / "modelo_version.txt").write_text(version.version, encoding="utf-8")
    print("Exportada versión", version.version, "corrida", version.run_id)


if __name__ == "__main__":
    exportar()
