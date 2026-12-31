"""Registro del modelo de tarifas: entrenar, comparar, promover y volver atras.

    python registro.py entrenar 60 2     registra una version (arboles, profundidad)
    python registro.py promover 1        la compara con el champion y decide
    python registro.py rollback          vuelve al champion anterior
    python registro.py versiones         muestra el registro
"""

import hashlib
import logging
import subprocess
import sys
import warnings

import mlflow
import mlflow.sklearn
import numpy as np
import pandas as pd
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException
from mlflow.models import infer_signature
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.pipeline import Pipeline

from preparacion_taxis import dividir, preparacion

logging.getLogger("mlflow").setLevel(logging.ERROR)
warnings.filterwarnings("ignore", category=UserWarning)
NOMBRE = "tarifa-servicio"
DATOS = "viajes_features.csv"
cliente = MlflowClient()
X_ent, X_prueba, y_ent, y_prueba = dividir(pd.read_csv(DATOS))


def commit():
    """El commit del codigo con que se entreno."""
    r = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True)
    return r.stdout.strip() or "sin commit"


def entrenar(arboles, profundidad):
    modelo = Pipeline([
        ("preparar", preparacion()),
        ("modelo", GradientBoostingRegressor(n_estimators=arboles, max_depth=profundidad, random_state=42)),
    ]).fit(X_ent, y_ent)
    mae = np.abs(y_prueba - modelo.predict(X_prueba)).mean()
    linaje = {}
    # TODO 1: llena el linaje con "huella_datos" (los 12 primeros caracteres del
    # md5 de DATOS) y "commit" (la funcion de arriba).
    mlflow.set_experiment("tarifa-servicio")
    with mlflow.start_run(run_name=f"boosting-{arboles}-{profundidad}"):
        mlflow.log_params({"n_estimators": arboles, "max_depth": profundidad, **linaje})
        mlflow.log_metric("mae_prueba", mae)
        registro = mlflow.sklearn.log_model(modelo, "modelo", signature=infer_signature(X_prueba, modelo.predict(X_prueba)), registered_model_name=NOMBRE)
    print(f"Version {registro.registered_model_version}: MAE {mae:.4f}")


def version_de(alias):
    try:
        return cliente.get_model_version_by_alias(NOMBRE, alias).version
    except MlflowException:
        return None


def errores(version):
    modelo = mlflow.sklearn.load_model(f"models:/{NOMBRE}/{version}")
    return np.abs(y_prueba.to_numpy() - modelo.predict(X_prueba))


def mejora(version, champion):
    """Intervalo de 95% de cuanto baja el error, con los mismos viajes para los dos."""
    diferencia = errores(champion) - errores(version)
    azar = np.random.default_rng(42)
    promedios = [azar.choice(diferencia, len(diferencia)).mean() for _ in range(2000)]
    return diferencia.mean(), *np.percentile(promedios, [2.5, 97.5])


def promover(version):
    champion = version_de("champion")
    if champion is None:
        decision = "primera version"
    else:
        cliente.set_registered_model_alias(NOMBRE, "challenger", version)
        media, desde, hasta = mejora(version, champion)
        print(f"Baja el error en {media:.4f} dolares por viaje, intervalo [{desde:.4f}, {hasta:.4f}]")
        # TODO 2: promueve solo si todo el intervalo esta por encima de 0. Es la misma
        # regla de la clase 11.2.
        gana = media > 0
        decision = "aprobada" if gana else "rechazada"
    cliente.set_model_version_tag(NOMBRE, version, "decision", decision)
    cliente.set_model_version_tag(NOMBRE, version, "comparada_con", champion or "ninguna")
    if decision != "rechazada":
        # TODO 3: antes de mover el alias "champion", deja "anterior" en la version que
        # sale. Sin eso no sabes a cual volver.
        cliente.set_registered_model_alias(NOMBRE, "champion", version)
    print(f"Version {version}: {decision}. Champion: version {version_de('champion')}")


def rollback():
    anterior = version_de("anterior")
    if anterior is None:
        raise SystemExit("No hay version anterior")
    # TODO 5: mueve el alias "champion" a la version anterior.
    print(f"Champion: version {version_de('champion')}")


def versiones():
    alias = cliente.get_registered_model(NOMBRE).aliases
    for v in sorted(cliente.search_model_versions(f"name='{NOMBRE}'"), key=lambda v: int(v.version)):
        corrida = cliente.get_run(v.run_id).data
        suyos = [a for a, version in alias.items() if str(version) == str(v.version)]
        print(f"v{v.version}  MAE {corrida.metrics['mae_prueba']:.4f}  datos {corrida.params.get('huella_datos')}  commit {corrida.params.get('commit')}  {v.tags.get('decision', '-')}  {suyos}")


if __name__ == "__main__":
    accion, *resto = sys.argv[1:] or ["versiones"]
    if accion == "entrenar":
        entrenar(int(resto[0]), int(resto[1]))
    elif accion == "promover":
        promover(resto[0])
    elif accion == "rollback":
        rollback()
    else:
        versiones()
