"""Preparacion de viajes_features.csv para las clases 10.1 a 14.1.

    from preparacion_taxis import dividir, preparacion

Sigue la idea del pipeline de la clase 09.2, con tres diferencias:
- No usa add_indicator: el modelo recibe 25 columnas, no 26.
- Usa es_fin_de_semana, que ya viene en viajes_features.csv. features_tarifa.py
  de la 09.2 no la calcula.
- dividir separa por fecha (las dos ultimas semanas son la prueba), no al azar.

No lo modifiques: si cambia la preparacion, los resultados de los modelos
dejan de ser comparables.
"""

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

NUMERICAS = ["distancia_km", "pasajeros"]
YA_LISTAS = ["hora_sin", "hora_cos", "es_fin_de_semana", "es_hora_pico", "es_tarifa_fija"]
CATEGORICAS = ["zona_origen", "zona_destino", "metodo_pago"]
OBJETIVO = "tarifa"
CORTE = "2026-10-18"


def dividir(viajes):
    """La prueba son las dos ultimas semanas: en produccion el modelo siempre
    predice dias que no ha visto."""
    viajes = viajes.sort_values("fecha_hora_inicio").reset_index(drop=True)
    X, y = viajes[NUMERICAS + YA_LISTAS + CATEGORICAS], viajes[OBJETIVO]
    antes = viajes["fecha_hora_inicio"] < CORTE
    return X[antes], X[~antes], y[antes], y[~antes]


def preparacion():
    return ColumnTransformer([
        ("numericas", Pipeline([
            ("imputar", SimpleImputer(strategy="median")),
            ("escalar", StandardScaler()),
        ]), NUMERICAS),
        ("ya_listas", "passthrough", YA_LISTAS),
        ("categoricas", Pipeline([
            ("imputar", SimpleImputer(strategy="most_frequent")),
            ("codificar", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]), CATEGORICAS),
    ])
