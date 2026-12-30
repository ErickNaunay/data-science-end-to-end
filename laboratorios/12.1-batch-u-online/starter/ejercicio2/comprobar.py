"""python comprobar.py     imprime OK o revisa por cada paso. No lo modifiques."""

import os
import tempfile

import joblib
import pandas as pd

import puntuar_pagos as pp


def comprobar(numero, prueba):
    try:
        correcto = bool(prueba())
    except Exception:
        correcto = False
    print(f"Paso {numero}: {'OK' if correcto else 'revisa'}")


if not os.path.exists("modelo_fraude.joblib"):
    raise SystemExit("Corre primero python entrenar_fraude.py")
modelo, pagos = joblib.load("modelo_fraude.joblib"), pd.read_csv("pagos_ayer.csv")
ejemplo = pd.DataFrame({"id_pago": [1, 2, 3, 4], "probabilidad_fraude": [0.05, 0.40, 0.10, 0.90]})


def paso_1():
    puntuados = pp.puntuar_lote(modelo, pagos)
    p = puntuados["probabilidad_fraude"]
    return puntuados["id_pago"].tolist() == pagos["id_pago"].tolist() and p.between(0, 1).all() and p.nunique() > 50 and p.mean() < 0.3


def paso_2():
    salida = pp.con_linaje(ejemplo, "v1", "2026-11-03")
    return (salida["version_modelo"] == "v1").all() and (salida["fecha_lote"] == "2026-11-03").all() and "version_modelo" not in ejemplo


def paso_4():
    with tempfile.TemporaryDirectory() as carpeta:
        ruta = os.path.join(carpeta, "salida.csv")
        for fecha in ["2026-11-02", "2026-11-03", "2026-11-03"]:
            pp.guardar(ejemplo.assign(version_modelo="v1", fecha_lote=fecha), ruta, fecha)
        return len(pd.read_csv(ruta)) == 8


comprobar(1, paso_1)
comprobar(2, paso_2)
comprobar(3, lambda: pp.a_revisar(ejemplo, 0.10)["id_pago"].tolist() == [4, 2, 3])
comprobar(4, paso_4)
comprobar(5, lambda: pp.resumen(ejemplo, ejemplo, 0.10) == {"leidos": 4, "puntuados": 4, "proporcion_a_revisar": 0.75})
