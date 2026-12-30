"""Estima cada noche la tarifa de los viajes reservados para el dia siguiente.

    python predecir_lote.py                      procesa viajes_programados.csv
    python predecir_lote.py --fecha 2026-11-05   con la fecha del lote

Por la manana la app lee la tarifa de la tabla. Nadie espera al modelo.
"""

import argparse
import hashlib
import os

import joblib
import pandas as pd

from preparacion_taxis import CATEGORICAS, NUMERICAS, YA_LISTAS

RUTA_MODELO = "modelo_tarifa.joblib"
RUTA_LOTE = "viajes_programados.csv"
RUTA_SALIDA = "tarifas_estimadas.csv"
COLUMNAS = NUMERICAS + YA_LISTAS + CATEGORICAS


def huella(ruta):
    with open(ruta, "rb") as archivo:
        return hashlib.md5(archivo.read()).hexdigest()[:12]


def predecir_lote(modelo, viajes, version_modelo, fecha_lote):
    """Una fila por viaje, en el mismo orden, con su linaje."""
    # TODO 1: estima la tarifa con modelo.predict sobre viajes[COLUMNAS].
    tarifa = pd.Series(20.0, index=viajes.index)
    salida = pd.DataFrame({"id_viaje": viajes["id_viaje"], "tarifa_estimada": tarifa}).round(2)
    # TODO 2: agrega el linaje: version_modelo y fecha_lote. Con esas columnas
    # sabes que modelo produjo cada tarifa.
    return salida


def guardar(predicciones, ruta, fecha_lote):
    """Si el lote se vuelve a correr, reemplaza sus filas y no las duplica."""
    if os.path.exists(ruta):
        anteriores = pd.read_csv(ruta)
        # TODO 3: conserva de anteriores solo las filas de otras fechas.
        predicciones = pd.concat([anteriores, predicciones], ignore_index=True)
    predicciones.to_csv(ruta, index=False)
    return len(predicciones)


if __name__ == "__main__":
    opciones = argparse.ArgumentParser()
    opciones.add_argument("--fecha", default="2026-11-05")
    fecha = opciones.parse_args().fecha

    viajes = pd.read_csv(RUTA_LOTE)
    predicciones = predecir_lote(joblib.load(RUTA_MODELO), viajes, huella(RUTA_MODELO), fecha)
    filas = guardar(predicciones, RUTA_SALIDA, fecha)
    print(predicciones.head(3).to_string(index=False))
    print(f"{len(viajes)} viajes leidos. {RUTA_SALIDA} tiene {filas} filas.")
