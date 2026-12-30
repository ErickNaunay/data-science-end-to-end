"""Calcula cada madrugada la probabilidad de fraude de los pagos del dia anterior
y arma la cola que el equipo de revision trabaja durante el dia.

    python puntuar_pagos.py
"""

import hashlib
import os

import joblib
import pandas as pd

from preparacion_pagos import agregar_features, columnas

UMBRAL = 0.10


def huella(ruta):
    with open(ruta, "rb") as archivo:
        return hashlib.md5(archivo.read()).hexdigest()[:12]


def puntuar_lote(modelo, pagos):
    """Una fila por pago: id_pago y probabilidad_fraude con 4 decimales."""
    # TODO 1: prepara los pagos con agregar_features y columnas, y calcula la
    # probabilidad de la clase 1.
    return None


def con_linaje(puntuados, version_modelo, fecha_lote):
    # TODO 2: devuelve una copia con las columnas version_modelo y fecha_lote.
    return None


def a_revisar(puntuados, umbral):
    # TODO 3: devuelve los pagos con probabilidad mayor o igual al umbral, del mas
    # sospechoso al menos sospechoso.
    return None


def guardar(filas, ruta, fecha_lote):
    # TODO 4: guarda las filas en ruta. Si el archivo ya existe, conserva las de
    # otras fechas y reemplaza las de fecha_lote.
    return None


def resumen(pagos, puntuados, umbral):
    """Lo que se revisa cada manana antes de usar el lote."""
    # TODO 5: devuelve un diccionario con leidos (pagos del lote), puntuados (filas
    # con probabilidad) y proporcion_a_revisar (con 3 decimales).
    return None


if __name__ == "__main__":
    pagos = pd.read_csv("pagos_ayer.csv")
    fecha = pagos["fecha_hora"].iloc[0][:10]
    puntuados = puntuar_lote(joblib.load("modelo_fraude.joblib"), pagos)
    if puntuados is None:
        raise SystemExit("Falta el TODO 1")
    puntuados = con_linaje(puntuados, huella("modelo_fraude.joblib"), fecha)
    if puntuados is None:
        raise SystemExit("Falta el TODO 2")
    guardar(puntuados, "pagos_puntuados.csv", fecha)
    print(resumen(pagos, puntuados, UMBRAL))
    print(a_revisar(puntuados, UMBRAL))
