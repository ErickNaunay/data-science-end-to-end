"""Mueve el alias local tras una decisión de promoción o reversión."""
import sys
from mlflow import MlflowClient
from servicio.registrar_modelo import NOMBRE


if __name__ == "__main__":
    version = sys.argv[1]
    cliente = MlflowClient()
    cliente.set_registered_model_alias(NOMBRE, "produccion", version)
    print("Producción:", cliente.get_model_version_by_alias(NOMBRE, "produccion").version)
