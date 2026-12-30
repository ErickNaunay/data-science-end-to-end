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
    """El umbral mas barato en validacion."""
    # TODO 2: elige el umbral de UMBRALES con menor costo total.
    return 0.5


def le_gana(costo_champion, costo_nuevo):
    """El champion se reemplaza solo si el intervalo de la mejora esta sobre 0."""
    diferencia = costo_champion - costo_nuevo
    azar = np.random.default_rng(42)
    desde, hasta = np.percentile([azar.choice(diferencia, len(diferencia)).mean() for _ in range(1000)], [2.5, 97.5])
    print(f"Mejora por reserva: {diferencia.mean():.2f} euros [{desde:.2f}, {hasta:.2f}]")
    # TODO 3: devuelve True solo si todo el intervalo esta sobre 0.
    return True


def registrar(nombre, modelo, umbral, costo_total, recall, promover):
    """Registra el modelo con su umbral. La version que estaba queda como "anterior"."""
    with mlflow.start_run(run_name=nombre):
        mlflow.log_params({"modelo": nombre, "umbral": umbral, "columnas": ", ".join(NUMERICAS + CATEGORICAS)})
        mlflow.log_metrics({"costo_validacion": costo_total, "recall_validacion": recall})
        version = mlflow.sklearn.log_model(modelo, "modelo", registered_model_name=MODELO).registered_model_version
    cliente.set_model_version_tag(MODELO, str(version), "umbral", str(umbral))
    if promover:
        try:
            cliente.set_registered_model_alias(MODELO, "anterior", cliente.get_model_version_by_alias(MODELO, "champion").version)
        except MlflowException:
            pass
        cliente.set_registered_model_alias(MODELO, "champion", str(version))
    return version


if __name__ == "__main__":
    mlflow.set_experiment(MODELO)
    entrenamiento, validacion = leer("entrenamiento"), leer("validacion")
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
        costos = costo(cancelo, probabilidad, umbral)
        recall = float((probabilidad[cancelo == 1] >= umbral).mean())
        promover = costo_champion is None or le_gana(costo_champion, costos)
        if promover:
            costo_champion = costos
        version = registrar(nombre, modelo, umbral, int(costos.sum()), recall, promover)
        print(f"{nombre:10s} umbral {umbral}  costo {costos.sum()}  recall {recall:.2f}  AUC {roc_auc_score(cancelo, probabilidad):.3f}  version {version}  champion: {promover}")
