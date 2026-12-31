"""python comprobar.py     imprime OK o revisa por cada paso de los ejercicios 2 y 3. No lo modifiques."""

import logging
import re
import uuid

import duckdb
import mlflow
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier

import comun
import entrenar
import monitorear
import puntuar

logging.getLogger("mlflow").setLevel(logging.ERROR)


def comprobar(numero, prueba):
    try:
        correcto = bool(prueba())
    except (Exception, SystemExit):
        correcto = False
    print(f"  Paso {numero}: {'OK' if correcto else 'revisa'}")


AL_RESERVAR = {"lead_time", "noches", "mes", "adults", "children", "adr", "previous_cancellations", "previous_bookings_not_canceled",
               "days_in_waiting_list", "total_of_special_requests", "meal", "market_segment", "distribution_channel",
               "reserved_room_type", "deposit_type", "customer_type", "agent"}
azar = np.random.default_rng(0)
modelo = DummyClassifier(strategy="prior").fit(np.zeros((4, 1)), [1, 0, 0, 0])
reservas = pd.DataFrame({"id_reserva": [7, 8, 9], "arrival_date": pd.to_datetime(["2017-08-07"] * 3).date})


def periodos():
    con = duckdb.connect(comun.RUTA_DB, read_only=True)
    filas = con.execute("SELECT periodo, count(*) FROM reservas_modelo GROUP BY 1").fetchall()
    con.close()
    return dict(filas) == {"entrenamiento": 26873, "validacion": 6187, "produccion": 6986}


def registro():
    entrenar.MODELO = "comprobacion-" + uuid.uuid4().hex[:8]
    mlflow.set_experiment("comprobaciones")
    versiones = [int(entrenar.registrar("prueba", modelo, 0.4, 100, 0.5, promover)) for promover in [True, False, True]]
    alias = {a: int(entrenar.cliente.get_model_version_by_alias(entrenar.MODELO, a).version) for a in ["champion", "anterior"]}
    return versiones == [1, 2, 3] and alias == {"champion": 3, "anterior": 1} and entrenar.cliente.get_model_version(entrenar.MODELO, "2").tags["umbral"] == "0.4"


def filas():
    f = puntuar.puntuar(modelo, reservas, 0.25, "4", "2017-08-07")
    columnas = ["id_reserva", "arrival_date", "probabilidad", "revender", "version_modelo", "semana"]
    return list(f.columns) == columnas and f["revender"].all() and (f["version_modelo"] == 4).all() and not puntuar.puntuar(modelo, reservas, 0.3, "4", "x")["revender"].any()


def sin_duplicar():
    con = duckdb.connect()
    f = pd.DataFrame({"id_reserva": [7, 8, 9], "arrival_date": reservas["arrival_date"], "probabilidad": 0.25, "revender": True, "version_modelo": 4, "semana": "2017-08-07"})
    puntuar.guardar(con, f.assign(semana="2017-07-31"), "2017-07-31")
    for version in [4, 5]:
        puntuar.guardar(con, f.assign(version_modelo=version), "2017-08-07")
    return con.execute("SELECT count(*), sum(version_modelo) FROM predicciones").fetchone() == (6, 27)


def decisiones():
    tabla = pd.DataFrame({"costo_modelo": [50, 100, 50, 50, 50], "costo_sin_modelo": [100] * 5, "recall": [0.5, 0.5, 0.4, 0.5, 0.5],
                          "psi": [0.1, 0.1, 0.1, 0.05, 0.3], "umbral_psi": [0.2, 0.2, 0.2, 0.02, 0.4]})
    return list(monitorear.decidir(tabla, 0.5)) == ["mantener", "retirar", "ajustar", "mantener", "mantener"]


def grupos():
    tabla = pd.DataFrame({"country": ["PRT"] * 4 + ["ESP"] * 6, "is_canceled": [0, 0, 1, 1] + [0] * 5 + [1], "revender": [True, False, True, True] + [True] + [False] * 5})
    return tuple(monitorear.reubicados(tabla)) == (0.5, 0.2)


def diapositiva():
    texto = open("decision.md").read().strip()
    titulo, *resto = texto.split("\n")
    lineas = [linea for linea in resto if linea.startswith("- ")]
    ahorro = (lambda m: int((m["costo_sin_modelo"] - m["costo_modelo"]).sum()))(pd.read_csv("monitoreo.csv"))
    numeros = [int(re.sub(r"\D", "", n)) for n in re.findall(r"\d[\d .]*", titulo)]
    return any(abs(n - ahorro) <= 0.05 * ahorro for n in numeros) and len(lineas) == 4 and all(len(linea.split(":", 1)[1].split()) >= 4 for linea in lineas) and len(texto.split()) <= 100


print("Ejercicio 2")
comprobar(1, periodos)
comprobar(2, lambda: set(comun.NUMERICAS + comun.CATEGORICAS) == AL_RESERVAR)
comprobar(3, lambda: entrenar.mejor_umbral(np.array([1, 1, 0, 0]), np.array([0.92, 0.71, 0.66, 0.2])) == 0.7)
comprobar(4, lambda: entrenar.le_gana(azar.normal(30, 5, 500), azar.normal(20, 5, 500)) is True and entrenar.le_gana(azar.normal(20, 40, 200), azar.normal(20, 40, 200)) is False)
comprobar(5, registro)
print("Ejercicio 3")
comprobar(1, filas)
comprobar(2, sin_duplicar)
comprobar(3, decisiones)
comprobar(4, grupos)
comprobar(5, diapositiva)
