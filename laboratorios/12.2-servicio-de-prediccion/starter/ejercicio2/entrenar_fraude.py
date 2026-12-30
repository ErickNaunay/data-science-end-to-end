"""Entrena el modelo de fraude de la clase 11.2 y lo guarda. No lo modifiques.

    python entrenar_fraude.py
"""

import joblib
import pandas as pd
from sklearn.ensemble import GradientBoostingClassifier
from sklearn.pipeline import Pipeline

from preparacion_pagos import agregar_features, columnas, preparacion

pagos = agregar_features(pd.read_csv("pagos_taxi.csv"))
modelo = Pipeline([("preparar", preparacion()), ("modelo", GradientBoostingClassifier(random_state=42))])
modelo.fit(columnas(pagos), pagos["es_fraude"])
joblib.dump(modelo, "modelo_fraude.joblib")
print(f"Modelo entrenado con {len(pagos)} pagos y guardado en modelo_fraude.joblib")
