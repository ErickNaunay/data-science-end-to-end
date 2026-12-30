"""Ejercicio 1: el pipeline de features de la tarifa.

    python3 ejercicio1_tarifa.py

Corre sin errores y sin los TODO resueltos.
"""

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import FunctionTransformer, OneHotEncoder, StandardScaler

from features_tarifa import agregar_features

viajes = pd.read_csv("viajes_features.csv")
CRUDAS = ["fecha_hora_inicio", "zona_origen", "zona_destino", "distancia_km", "pasajeros", "metodo_pago"]
NUMERICAS = ["distancia_km", "pasajeros"]
LISTAS = ["hora_sin", "hora_cos", "es_hora_pico", "es_tarifa_fija"]
CATEGORICAS = ["zona_origen", "zona_destino", "metodo_pago"]

X, y = viajes[CRUDAS], viajes["tarifa"]

print("Paso 1: dividir antes de calcular")
# TODO 1: la division va antes de aprender cualquier mediana o promedio. Usa
# train_test_split con test_size=0.2 y random_state=42.
X_ent, X_prueba, y_ent, y_prueba = X, X, y, y
print("Entrenamiento:", len(X_ent), " Prueba:", len(X_prueba))

print("\nPaso 2: la preparacion")
# TODO 2: add_indicator=True agrega una columna que dice si el valor faltaba.
# Activalo en el imputador de las numericas.
imputar = SimpleImputer(strategy="median")

# TODO 3: con una zona que no estaba en el entrenamiento, OneHotEncoder se
# detiene. Usa handle_unknown="ignore" para que quede en 0 en todas sus columnas.
codificar = OneHotEncoder(sparse_output=False)

preparacion = ColumnTransformer([
    ("numericas", Pipeline([("imputar", imputar), ("escalar", StandardScaler())]), NUMERICAS),
    ("listas", "passthrough", LISTAS),
    ("categoricas", Pipeline([("rellenar", SimpleImputer(strategy="most_frequent")), ("codificar", codificar)]), CATEGORICAS),
])

print("\nPaso 3: una sola funcion para entrenar y para responder")
# TODO 4: agregar_features se llama aqui a mano, y quien use el modelo tendria que
# acordarse de llamarla. Ponla como primer paso del Pipeline, con
# FunctionTransformer(agregar_features), y entrena con X_ent sin transformar.
pipeline = Pipeline([("preparar", preparacion), ("modelo", LinearRegression())])
pipeline.fit(agregar_features(X_ent), y_ent)
mae = mean_absolute_error(y_prueba, pipeline.predict(agregar_features(X_prueba)))
print(f"MAE en prueba: {mae:.4f}")
print("Columnas que recibe el modelo:", len(pipeline.named_steps["preparar"].get_feature_names_out()))

imputador = pipeline.named_steps["preparar"].named_transformers_["numericas"].named_steps["imputar"]
print("Medianas aprendidas:", imputador.statistics_, " de entrenamiento:", X_ent[NUMERICAS].median().to_numpy())

print("\nPaso 4: guardar y usar con datos crudos")
joblib.dump(pipeline, "pipeline_tarifa.joblib")
cargado = joblib.load("pipeline_tarifa.joblib")
nuevos = pd.DataFrame([
    {"fecha_hora_inicio": "2026-11-02 08:15", "zona_origen": "JFK Airport", "zona_destino": "Midtown", "distancia_km": 24.0, "pasajeros": 2, "metodo_pago": "tarjeta"},
    {"fecha_hora_inicio": "2026-11-02 23:40", "zona_origen": "Bronx", "zona_destino": "Harlem", "distancia_km": np.nan, "pasajeros": np.nan, "metodo_pago": "efectivo"},
])
try:
    print("Tarifas estimadas:", cargado.predict(nuevos).round(2))
except (ValueError, KeyError) as error:
    print("No pudo responder:", str(error).splitlines()[0])
