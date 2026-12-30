"""Entrena el modelo elegido en la clase 11.2 con todos los viajes y lo guarda.

    python entrenar.py

La prueba ya cumplio su funcion. El modelo que se usa se entrena con todos los
datos disponibles. No lo modifiques.
"""

import joblib
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.pipeline import Pipeline

from preparacion_taxis import CATEGORICAS, NUMERICAS, OBJETIVO, YA_LISTAS, preparacion

viajes = pd.read_csv("viajes_features.csv")
modelo = Pipeline([("preparar", preparacion()), ("modelo", GradientBoostingRegressor(random_state=42))])
modelo.fit(viajes[NUMERICAS + YA_LISTAS + CATEGORICAS], viajes[OBJETIVO])
joblib.dump(modelo, "modelo_tarifa.joblib")
print(f"Modelo entrenado con {len(viajes)} viajes y guardado en modelo_tarifa.joblib")
