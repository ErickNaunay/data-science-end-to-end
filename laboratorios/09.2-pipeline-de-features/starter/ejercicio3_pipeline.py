"""Ejercicio 3: pipeline completo para los pagos.

    python3 ejercicio3_pipeline.py

Al final dice OK o revisa por cada paso.
"""

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from features_pagos import agregar_features

azar = np.random.default_rng(93)
pagos = pd.read_csv("pagos_taxi.csv")
pagos.loc[azar.choice(len(pagos), 400, replace=False), "viajes_previos"] = np.nan
CRUDAS = ["fecha_hora", "metodo", "monto", "distancia_km", "tarjeta_nueva", "intentos_fallidos", "viajes_previos"]
X_ent, X_prueba, y_ent, y_prueba = train_test_split(
    pagos[CRUDAS], pagos["es_fraude"], test_size=0.2, random_state=42, stratify=pagos["es_fraude"]
)

NUMERICAS = ["monto", "distancia_km", "monto_por_km", "intentos_fallidos", "viajes_previos"]
LISTAS = ["tarjeta_nueva", "es_madrugada"]
CATEGORICAS = ["metodo"]

# TODO 1: completa agregar_features en features_pagos.py: crea monto_por_km y
# es_madrugada (1 de 0 a 5 de la manana).

# TODO 2: preparacion es un ColumnTransformer con tres partes: NUMERICAS (imputar
# con la mediana y el indicador de faltante, y escalar), LISTAS sin cambios, y
# CATEGORICAS con one-hot que acepte valores nuevos (sparse_output=False).
preparacion = None

# TODO 3: pipeline recibe las columnas crudas: primero agregar_features, despues
# la preparacion y al final LogisticRegression(max_iter=1000). Entrenalo.
pipeline = None

# TODO 4: guarda el pipeline en pipeline_pagos.joblib, cargalo y deja en
# probabilidad la probabilidad de fraude de nuevo, sin transformarlo a mano.
nuevo = pd.DataFrame([{
    "fecha_hora": "2026-11-03 02:10", "metodo": "cripto", "monto": 16.0, "distancia_km": 3.1,
    "tarjeta_nueva": 1, "intentos_fallidos": 2, "viajes_previos": np.nan,
}])
probabilidad = None
print("Probabilidad de fraude del pago nuevo:", probabilidad)

# TODO 5: deja en columnas_en_1 cuantas columnas de metodo quedan en 1 para ese
# pago. "cripto" no estaba en el entrenamiento.
columnas_en_1 = None
print("Columnas de metodo en 1:", columnas_en_1)


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


prueba = agregar_features(nuevo)
comprobar(1, {"monto_por_km", "es_madrugada"} <= set(prueba.columns) and abs(prueba["monto_por_km"].iloc[0] - 16 / 3.1) < 1e-9 and prueba["es_madrugada"].iloc[0] == 1)
nombres = list(preparacion.get_feature_names_out()) if hasattr(preparacion, "transformers_") else []
comprobar(2, any("missingindicator" in n for n in nombres) and len(nombres) == 11)
comprobar(3, isinstance(pipeline, Pipeline) and len(pipeline.steps) == 3 and pipeline.score(X_prueba, y_prueba) > 0.9)
comprobar(4, probabilidad is not None and 0.2 < probabilidad < 1)
comprobar(5, columnas_en_1 == 0)
