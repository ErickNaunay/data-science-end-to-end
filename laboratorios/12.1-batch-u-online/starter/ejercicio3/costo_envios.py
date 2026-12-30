"""Estima el costo de un lote de envios. Funciona bien: no lo modifiques.

Tu trabajo es escribir las pruebas que avisen el dia que alguien lo dane.
"""

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LinearRegression
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

COLUMNAS = ["peso_kg", "distancia_km", "tipo"]


def entrenar(ruta="envios.csv"):
    datos = pd.read_csv(ruta)
    preparar = ColumnTransformer([("num", "passthrough", ["peso_kg", "distancia_km"]), ("cat", OneHotEncoder(handle_unknown="ignore"), ["tipo"])])
    return Pipeline([("preparar", preparar), ("modelo", LinearRegression())]).fit(datos[COLUMNAS], datos["costo"])


def estimar_lote(modelo, envios, version_modelo):
    """Una fila por envio, en el mismo orden, con id_envio, costo_estimado y version_modelo."""
    entrada = envios[COLUMNAS].copy()
    salida = pd.DataFrame({"id_envio": envios["id_envio"].to_numpy(), "costo_estimado": modelo.predict(entrada).round(2)})
    salida["version_modelo"] = version_modelo
    return salida
