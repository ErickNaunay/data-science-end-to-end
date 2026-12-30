"""Paso 2: entrena tres modelos, elige con una prueba y registra los tres.

    python entrenar.py
"""

import logging

import mlflow
import mlflow.sklearn
import numpy as np
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import Pipeline

from comun import CATEGORICAS, MODELO, NUMERICAS, UMBRALES, costo, leer, preparacion

logging.getLogger("mlflow").setLevel(logging.ERROR)
cliente = MlflowClient()


def mejor_umbral(cancelo, probabilidad):
    # EJERCICIO 2, PASO 3: devuelve el umbral de UMBRALES con menor costo total.
    return None


def le_gana(costo_champion, costo_nuevo):
    # EJERCICIO 2, PASO 4: con bootstrap pareado (1000 muestras, semilla 42), devuelve True solo
    # si el intervalo de 95% de costo_champion - costo_nuevo esta completo sobre 0.
    return None


def registrar(nombre, modelo, umbral, costo_total, recall, promover):
    # EJERCICIO 2, PASO 5: en una corrida llamada nombre registra los parametros modelo, umbral
    # y columnas, las metricas costo_validacion y recall_validacion, y el modelo con
    # registered_model_name=MODELO. Pon la etiqueta umbral en la version. Si promover es
    # True, deja "anterior" en el champion de ese momento, si hay uno, y mueve "champion" a la
    # nueva. Devuelve la version.
    return None


if __name__ == "__main__":
    mlflow.set_experiment(MODELO)
    entrenamiento, validacion = leer("entrenamiento"), leer("validacion")
    if validacion.empty:
        raise SystemExit("Falta el paso 1 del ejercicio 2")
    cancelo = validacion["is_canceled"]
    print("Sin modelo:", int(cancelo.sum() * 100), "euros en validacion")
    candidatos = {
        "linea base": (preparacion(["lead_time"], ["deposit_type"]), LogisticRegression(max_iter=2000)),
        "logistica": (preparacion(), LogisticRegression(max_iter=2000)),
        "boosting": (preparacion(), HistGradientBoostingClassifier(random_state=42)),
    }
    costo_champion = None
    for nombre, (preparar, estimador) in candidatos.items():
        modelo = Pipeline([("preparar", preparar), ("modelo", estimador)]).fit(entrenamiento, entrenamiento["is_canceled"])
        probabilidad = modelo.predict_proba(validacion)[:, 1]
        umbral = mejor_umbral(cancelo, probabilidad)
        if umbral is None:
            raise SystemExit("Falta el paso 3 del ejercicio 2")
        costos = costo(cancelo, probabilidad, umbral)
        recall = float((probabilidad[cancelo == 1] >= umbral).mean())
        promover = costo_champion is None or le_gana(costo_champion, costos)
        if promover:
            costo_champion = costos
        version = registrar(nombre, modelo, umbral, int(costos.sum()), recall, promover)
        print(f"{nombre:10s} umbral {umbral}  costo {costos.sum()}  recall {recall:.2f}  AUC {roc_auc_score(cancelo, probabilidad):.3f}  version {version}  champion: {promover}")
