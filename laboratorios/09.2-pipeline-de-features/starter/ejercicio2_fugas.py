"""Ejercicio 2: encontrar y corregir fugas de informacion.

    python3 ejercicio2_fugas.py

La funcion version_con_fugas es de un companero: reporta un AUC casi perfecto.
Tiene cuatro fugas. Al final dice OK o revisa por cada paso.
"""

import numpy as np
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

azar = np.random.default_rng(92)
pagos = pd.read_csv("pagos_taxi.csv")
pagos["monto_por_km"] = pagos["monto"] / pagos["distancia_km"]
# dias_hasta_reclamo se llena cuando el banco avisa del fraude.
pagos["dias_hasta_reclamo"] = np.where(pagos["es_fraude"] == 1, azar.integers(5, 30, len(pagos)), 0)
pagos.loc[azar.choice(len(pagos), 500, replace=False), "viajes_previos"] = np.nan
# El sistema guardo dos veces algunos pagos.
pagos = pd.concat([pagos, pagos.sample(900, random_state=1)], ignore_index=True)

COLUMNAS = ["monto", "distancia_km", "monto_por_km", "tarjeta_nueva", "intentos_fallidos", "viajes_previos", "dias_hasta_reclamo"]


def version_con_fugas():
    datos = pagos.copy()
    datos["viajes_previos"] = datos["viajes_previos"].fillna(datos["viajes_previos"].median())
    datos[COLUMNAS] = StandardScaler().fit_transform(datos[COLUMNAS])
    ent, prueba = train_test_split(datos, test_size=0.2, random_state=42)
    modelo = LogisticRegression(max_iter=1000).fit(ent[COLUMNAS], ent["es_fraude"])
    return roc_auc_score(prueba["es_fraude"], modelo.predict_proba(prueba[COLUMNAS])[:, 1])


print(f"AUC del companero: {version_con_fugas():.4f}")

# TODO 1: escribe la columna que no existe al momento del cobro.
columna_del_futuro = None
COLUMNAS_VALIDAS = [c for c in COLUMNAS if c != columna_del_futuro]

# TODO 2: el mismo pago aparece en entrenamiento y en prueba. Deja en unicos un
# pago por id_pago.
unicos = pagos
print("Pagos:", len(pagos), " unicos:", len(unicos))

# TODO 3: divide unicos en ent y prueba (test_size=0.2, random_state=42,
# estratificado por es_fraude) antes de aprender nada.
ent, prueba = unicos, unicos

# TODO 4: arma un Pipeline que impute con la mediana, escale y entrene la
# regresion logistica (max_iter=1000), y entrenalo solo con ent.
pipeline = None

# TODO 5: deja en auc el AUC del pipeline en prueba.
auc = None
print("AUC sin fugas:", auc)


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


comprobar(1, columna_del_futuro == "dias_hasta_reclamo")
comprobar(2, len(unicos) == pagos["id_pago"].nunique())
comprobar(3, len(ent) + len(prueba) == len(unicos) and not set(ent["id_pago"]) & set(prueba["id_pago"]))
vistas = pipeline.named_steps["escalar"].n_samples_seen_ if isinstance(pipeline, Pipeline) and "escalar" in pipeline.named_steps else 0
comprobar(4, np.max(vistas) == len(ent) < len(unicos))
comprobar(5, auc is not None and 0.6 < auc < 0.9)
