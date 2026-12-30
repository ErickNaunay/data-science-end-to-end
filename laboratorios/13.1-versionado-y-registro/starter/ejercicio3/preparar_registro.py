"""python preparar_registro.py     crea el registro del ejercicio. No lo modifiques.

Registra dos versiones del modelo de alquileres. La 2 es champion y se entreno con
un archivo danado: cobra de menos en Cumbaya. Tambien escribe predicciones.jsonl.
"""

import hashlib
import json
import logging

import mlflow
import mlflow.sklearn
import pandas as pd
from mlflow import MlflowClient
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

logging.getLogger("mlflow").setLevel(logging.ERROR)
NOMBRE = "alquiler-servicio"
NUM = ["area_m2", "habitaciones", "antiguedad", "amoblado"]
cliente = MlflowClient()
try:
    cliente.delete_registered_model(NOMBRE)
except Exception:
    pass
mlflow.set_experiment("alquiler-servicio")

datos = pd.read_csv("alquileres.csv")
danados = datos.copy()
danados.loc[danados["barrio"] == "Cumbayá", "alquiler"] //= 10
modelos = {}
for version, (tabla, commit) in enumerate([(datos, "a41c9e2"), (danados, "7be0d15")], start=1):
    preparar = ColumnTransformer([("num", "passthrough", NUM), ("cat", OneHotEncoder(handle_unknown="ignore"), ["barrio"])])
    modelos[version] = Pipeline([("preparar", preparar), ("modelo", GradientBoostingRegressor(random_state=42))]).fit(tabla, tabla["alquiler"])
    with mlflow.start_run(run_name=f"alquiler-{version}"):
        mlflow.log_params({"huella_datos": hashlib.md5(tabla.to_csv(index=False).encode()).hexdigest()[:12], "commit": commit, "filas": len(tabla)})
        mlflow.sklearn.log_model(modelos[version], "modelo", registered_model_name=NOMBRE)
cliente.set_registered_model_alias(NOMBRE, "anterior", "1")
cliente.set_registered_model_alias(NOMBRE, "champion", "2")

casos = datos[datos["barrio"].isin(["Cumbayá", "Centro"])].sample(40, random_state=5)
with open("predicciones.jsonl", "w") as archivo:
    for i, (_, fila) in enumerate(casos.iterrows()):
        version = 1 if i < 15 else 2
        entrada = fila[["barrio"] + NUM].to_dict()
        alquiler = round(float(modelos[version].predict(pd.DataFrame([entrada]))[0]), 2)
        archivo.write(json.dumps({"id_prediccion": f"p{i:03d}", "version_modelo": version, "entrada": entrada, "alquiler_estimado": alquiler}, default=int) + "\n")
print("Registro listo. Champion: version 2. Anterior: version 1. predicciones.jsonl tiene 40 lineas.")
