"""Paso 3: cada lunes puntua las llegadas de la semana con el champion.

    python puntuar.py 2017-08-07
"""

import logging
import sys

import duckdb
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient
from mlflow.exceptions import MlflowException

from comun import MODELO, RUTA_DB

logging.getLogger("mlflow").setLevel(logging.ERROR)


def champion():
    """El modelo, su umbral y su version, desde el registro."""
    try:
        version = MlflowClient().get_model_version_by_alias(MODELO, "champion")
    except MlflowException:
        raise SystemExit("No hay champion: corre primero python entrenar.py")
    return mlflow.sklearn.load_model(f"models:/{MODELO}/{version.version}"), float(version.tags["umbral"]), version.version


def puntuar(modelo, reservas, umbral, version, semana):
    # EJERCICIO 3, PASO 1: devuelve id_reserva, arrival_date, probabilidad (4 decimales),
    # revender (True desde el umbral), version_modelo (int) y semana, en ese orden.
    return None


def guardar(con, filas, semana):
    con.execute("CREATE TABLE IF NOT EXISTS predicciones (id_reserva BIGINT, arrival_date DATE, probabilidad DOUBLE, revender BOOLEAN, version_modelo INTEGER, semana VARCHAR)")
    # EJERCICIO 3, PASO 2: inserta las filas en predicciones. Repetir la semana reemplaza las
    # suyas y no duplica.
    pass


if __name__ == "__main__":
    semana = sys.argv[1] if len(sys.argv) > 1 else "2017-08-07"
    domingo = str((pd.Timestamp(semana) + pd.Timedelta(days=6)).date())
    con = duckdb.connect(RUTA_DB)
    reservas = con.execute("SELECT * FROM reservas_modelo WHERE arrival_date BETWEEN CAST(? AS DATE) AND CAST(? AS DATE) ORDER BY arrival_date, id_reserva", [semana, domingo]).df()
    modelo, umbral, version = champion()
    filas = puntuar(modelo, reservas, umbral, version, semana)
    if filas is None:
        raise SystemExit("Falta el paso 1 del ejercicio 3")
    guardar(con, filas, semana)
    guardadas = con.execute("SELECT count(*) FROM predicciones WHERE semana = ?", [semana]).fetchone()[0]
    con.close()
    print(filas.head(3).to_string(index=False))
    print(f"Semana {semana}: {len(reservas)} llegadas, {int(filas['revender'].sum())} para revender, {guardadas} filas guardadas, version {version}")
