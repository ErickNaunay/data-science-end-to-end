"""python entrenar_alquiler.py     entrena y guarda modelo_alquiler.joblib. No lo modifiques."""

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

NUM = ["area_m2", "habitaciones", "antiguedad", "amoblado"]
datos = pd.read_csv("alquileres.csv")
preparar = ColumnTransformer([("num", "passthrough", NUM), ("cat", OneHotEncoder(handle_unknown="ignore"), ["barrio"])])
modelo = Pipeline([("preparar", preparar), ("modelo", GradientBoostingRegressor(random_state=42))]).fit(datos, datos["alquiler"])
joblib.dump(modelo, "modelo_alquiler.joblib")
print("Guardado modelo_alquiler.joblib. Mediana de alquiler por m2:", round((datos["alquiler"] / datos["area_m2"]).median(), 2))
