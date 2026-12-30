"""Ciclo de vida del modelo de fraude. Cada candidato se registra y pasa a champion
solo si baja el costo.

    python ciclo_fraude.py
    python comprobar.py
"""

import logging

import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

from preparacion_pagos import agregar_features, columnas, preparacion

logging.getLogger("mlflow").setLevel(logging.ERROR)
NOMBRE, UMBRAL = "fraude-servicio", 0.10
COSTO_FRAUDE, COSTO_REVISION = 40, 3
cliente = MlflowClient()


def costo_por_pago(es_fraude, probabilidad):
    """40 dolares por fraude que pasa y 3 por pago legitimo que se revisa."""
    revisar = probabilidad >= UMBRAL
    return np.where(es_fraude & ~revisar, COSTO_FRAUDE, np.where(~es_fraude & revisar, COSTO_REVISION, 0))


def registrar(modelo, nombre_corrida, costo):
    # TODO 1: abre una corrida con ese nombre, registra la metrica "costo" y guarda el
    # modelo con registered_model_name=NOMBRE. Devuelve la version como int.
    return None


def version_de(alias):
    # TODO 2: devuelve la version con ese alias como int, o None si no existe
    # (get_model_version_by_alias lanza MlflowException).
    return None


def intervalo_de_mejora(costos_champion, costos_nuevo):
    # TODO 3: devuelve los percentiles 2.5 y 97.5 del promedio de
    # costos_champion - costos_nuevo, con 2000 muestras con reposicion y
    # np.random.default_rng(42).
    return None


def promover(version, intervalo):
    # TODO 4: si no hay champion, o si el intervalo completo es mayor a 0, la version
    # pasa a "champion" y la que estaba queda como "anterior". Devuelve True o False.
    # TODO 5: etiqueta la version con decision ("aprobada" o "rechazada") y
    # comparada_con (la version del champion de ese momento, o "ninguna").
    return None


if __name__ == "__main__":
    mlflow.set_experiment("fraude-servicio")
    pagos = agregar_features(pd.read_csv("pagos_taxi.csv")).sort_values("fecha_hora")
    entrenamiento, prueba = pagos[:4500], pagos[4500:]
    real = prueba["es_fraude"].to_numpy(dtype=bool)
    candidatos = {
        "logistica muy limitada": LogisticRegression(C=0.0005, max_iter=1000),
        "boosting": GradientBoostingClassifier(random_state=42),
        "boosting con mas arboles": GradientBoostingClassifier(n_estimators=130, random_state=42),
    }
    costos = {}
    for nombre, estimador in candidatos.items():
        modelo = Pipeline([("preparar", preparacion()), ("modelo", estimador)]).fit(columnas(entrenamiento), entrenamiento["es_fraude"])
        nuevos = costo_por_pago(real, modelo.predict_proba(columnas(prueba))[:, 1])
        version, champion = registrar(modelo, nombre, nuevos.sum()), version_de("champion")
        costos[version] = nuevos
        intervalo = intervalo_de_mejora(costos[champion], nuevos) if champion in costos else None
        print(f"{nombre:26s} version {version}  costo {nuevos.sum()}  mejora por pago {np.round(intervalo, 3) if intervalo else '-'}  promovida: {promover(version, intervalo)}")
    print("Champion:", version_de("champion"), " anterior:", version_de("anterior"))
