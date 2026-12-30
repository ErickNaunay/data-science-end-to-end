"""Rollback de un servicio con varias replicas.

    python preparar_registro.py
    python flota.py
    python comprobar.py

Cada replica lee el alias "champion" una sola vez, al arrancar.
"""

import json
import logging

import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient

logging.getLogger("mlflow").setLevel(logging.ERROR)
NOMBRE = "alquiler-servicio"
cliente = MlflowClient()


class Replica:
    """No la modifiques. reiniciar() vuelve a leer el alias y a cargar el modelo."""

    def __init__(self, nombre):
        self.nombre = nombre
        self.reiniciar()

    def reiniciar(self):
        self.version = int(cliente.get_model_version_by_alias(NOMBRE, "champion").version)
        self.modelo = mlflow.sklearn.load_model(f"models:/{NOMBRE}/{self.version}")

    def predecir(self, departamento):
        return round(float(self.modelo.predict(pd.DataFrame([departamento]))[0]), 2)


def leer_predicciones(ruta="predicciones.jsonl"):
    return [json.loads(linea) for linea in open(ruta)]


def linaje(id_prediccion, predicciones):
    # TODO 1: busca la prediccion y devuelve un diccionario con version_modelo,
    # run_id, huella_datos y commit. La version sabe su run_id
    # (cliente.get_model_version) y la corrida, sus parametros (cliente.get_run).
    return None


def afectadas(predicciones, version, barrio):
    # TODO 2: devuelve los id_prediccion que calculo esa version en ese barrio.
    return None


def mover_champion():
    # TODO 3: pon "champion" en la version que tiene el alias "anterior", y etiqueta
    # la version que sale con decision = "retirada".
    return None


def consistente(replicas):
    # TODO 4: devuelve True si todas las replicas sirven la version que hoy tiene el
    # alias "champion".
    return None


def rollback(replicas):
    # TODO 5: haz el rollback completo: mueve el alias, reinicia las replicas una por
    # una y devuelve True solo si al final todas quedaron en el champion.
    return None


if __name__ == "__main__":
    casa = {"barrio": "Cumbayá", "area_m2": 90, "habitaciones": 3, "antiguedad": 10, "amoblado": 0}
    replicas = [Replica(f"replica-{i}") for i in range(3)]
    predicciones = leer_predicciones()
    print("Antes:  ", {r.nombre: (r.version, r.predecir(casa)) for r in replicas})
    print("Linaje de p030:", linaje("p030", predicciones))
    print("Predicciones por corregir:", afectadas(predicciones, 2, "Cumbayá"))
    print("Rollback completo:", rollback(replicas))
    print("Despues:", {r.nombre: (r.version, r.predecir(casa)) for r in replicas})
