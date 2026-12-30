"""Los pasos que corre el flujo de Kestra. Tambien corren a mano:

    python reentrenar.py medir       dice si hay alerta
    python reentrenar.py entrenar    entrena un challenger y lo compara con el champion
    python reentrenar.py promover    lo pone en produccion
"""

import json
import shutil
import sys

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.pipeline import Pipeline

from features_taxis import agregar_features
from preparacion_taxis import CATEGORICAS, NUMERICAS, YA_LISTAS, preparacion

COLUMNAS = NUMERICAS + YA_LISTAS + CATEGORICAS
MAE_REFERENCIA = 1.30


def entrenar(datos):
    return Pipeline([("preparar", preparacion()), ("modelo", GradientBoostingRegressor(random_state=42))]).fit(datos[COLUMNAS], datos["tarifa"])


def error(modelo, datos):
    return (datos["tarifa"] - modelo.predict(datos[COLUMNAS])).abs().to_numpy()


viajes = agregar_features(pd.read_csv("viajes_noviembre.csv")).rename(columns={"tarifa_real": "tarifa"})
semana = pd.to_datetime(viajes["fecha_hora_inicio"]).dt.to_period("W").dt.start_time.astype(str)
anterior, ultima = viajes[semana == "2026-11-16"], viajes[semana == "2026-11-23"]
champion = entrenar(pd.read_csv("viajes_features.csv"))
paso = sys.argv[1]

if paso == "medir":
    mae = error(champion, ultima).mean()
    salida = {"mae": round(mae, 2), "alerta": bool(mae > 1.5 * MAE_REFERENCIA)}
elif paso == "entrenar":
    challenger = entrenar(anterior)
    mejora = error(champion, ultima) - error(challenger, ultima)
    azar = np.random.default_rng(42)
    desde, hasta = np.percentile([azar.choice(mejora, len(mejora)).mean() for _ in range(2000)], [2.5, 97.5])
    joblib.dump(challenger, "challenger.joblib")
    salida = {"mejora": round(mejora.mean(), 2), "desde": round(desde, 2), "hasta": round(hasta, 2), "gana": bool(desde > 0)}
else:
    shutil.copy("challenger.joblib", "modelo_tarifa.joblib")
    salida = {"promovido": True}

# Kestra lee esta linea y la deja en outputs.<tarea>.vars
print("::" + json.dumps({"outputs": salida}) + "::")
