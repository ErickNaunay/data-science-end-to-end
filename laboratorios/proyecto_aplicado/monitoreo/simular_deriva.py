"""Simula ventanas normales, data drift y concept drift en GrantMatch (muestra funcional).

Ejecutar desde laboratorios/proyecto_aplicado con GRANTMATCH_ROOT definido:
    python -m monitoreo.simular_deriva
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import average_precision_score
from sklearn.pipeline import make_pipeline

from modelado.datos_proyecto import cargar_desarrollo
from modelado.pipeline_proyecto import CATEGORICAS, NUMERICAS, cargar_y_dividir, construir_preparacion
from monitoreo.deriva import proporciones_categoricas, proporciones_numericas, psi

VENTANA = 300
N_SIM = 200
CATEGORIAS_AFINIDAD = ["igual", "distinto", "desconocido"]


def construir_referencia(x_ent):
    cortes_ant = sorted(set(float(c) for c in np.quantile(x_ent["antiguedad"].dropna(), [0.25, 0.50, 0.75])))
    return {
        "antiguedad": {
            "cortes": cortes_ant,
            "proporciones": [float(p) for p in proporciones_numericas(x_ent["antiguedad"].tolist(), cortes_ant)],
        },
        "afinidad_campo": {
            "categorias": CATEGORIAS_AFINIDAD,
            "proporciones": [float(p) for p in proporciones_categoricas(x_ent["afinidad_campo"].tolist(), CATEGORIAS_AFINIDAD)],
        },
    }


def medir_ventana(df_x, y_real, modelo, referencia):
    probs = modelo.predict_proba(df_x[NUMERICAS + CATEGORICAS])[:, 1]
    ap = average_precision_score(y_real, probs) if pd.Series(y_real).nunique() > 1 else float("nan")
    return {
        "psi_antiguedad": round(psi(referencia["antiguedad"]["proporciones"],
                                    proporciones_numericas(df_x["antiguedad"].tolist(), referencia["antiguedad"]["cortes"])), 4),
        "psi_afinidad": round(psi(referencia["afinidad_campo"]["proporciones"],
                                  proporciones_categoricas(df_x["afinidad_campo"].tolist(), referencia["afinidad_campo"]["categorias"])), 4),
        "ap": round(float(ap), 4),
    }


def main():
    x_ent, x_val, y_ent, y_val = cargar_y_dividir()
    _, meta = cargar_desarrollo()
    modelo = make_pipeline(
        construir_preparacion(),
        RandomForestClassifier(n_estimators=100, min_samples_leaf=10, random_state=42),
    ).fit(x_ent, y_ent)
    referencia = construir_referencia(x_ent)

    val = x_val.copy()
    val["label"] = y_val.values

    # 1. 200 ventanas normales (muestras de 300 pares de validación interna)
    normales = [medir_ventana(m, m["label"], modelo, referencia)
                for s in range(N_SIM)
                for m in [val.sample(VENTANA, replace=True, random_state=s)]]
    df_norm = pd.DataFrame(normales)

    # 2. Data drift: afluencia de programas recientes (antigüedad <= 2) y campos completos (peso 6x)
    es_shift = (val["antiguedad"] <= 2) | (val["afinidad_campo"] != "desconocido")
    pesos = np.where(es_shift, 6.0, 1.0)
    data_drift = [medir_ventana(m, m["label"], modelo, referencia)
                  for s in range(N_SIM)
                  for m in [val.sample(VENTANA, replace=True, weights=pesos, random_state=s)]]
    df_dd = pd.DataFrame(data_drift)

    # 3. Concept drift: mismas entradas que ventana normal, pero los vínculos verdaderos pasan a proyectos antiguos (> 8 años)
    concept_drift = []
    for s in range(N_SIM):
        rng = np.random.default_rng(s + 1000)
        m = val.sample(VENTANA, replace=True, random_state=s).copy()
        p_nuevo = np.where(m["antiguedad"] > 8, 0.25, 0.03)
        y_nuevo = (rng.random(len(m)) < p_nuevo).astype(int)
        if y_nuevo.sum() == 0:
            y_nuevo[0] = 1
        concept_drift.append(medir_ventana(m, y_nuevo, modelo, referencia))
    df_cd = pd.DataFrame(concept_drift)

    print("Fuente:", meta["fuente"], "| SHA-256:", meta["sha256"][:12])
    print("\nNormales (200 ventanas, mean / 95% / max):")
    print(df_norm.describe(percentiles=[0.95]).loc[["mean", "95%", "max"]].round(4).to_string())
    print("\nData drift (200 ventanas, mean):")
    print(df_dd.mean().round(4).to_string())
    print("\nConcept drift (200 ventanas, mean):")
    print(df_cd.mean().round(4).to_string())

    def alerta(df, u):
        return (df["psi_antiguedad"] > u) | (df["psi_afinidad"] > u)

    print("\nEvaluación de umbrales PSI:")
    for u in [0.15, 0.25, 0.35, 0.45, 0.55]:
        print(f"umbral={u:.2f} | falsas_alarmas={alerta(df_norm, u).mean():.3f} | deteccion_data_drift={alerta(df_dd, u).mean():.3f}")

    destino = Path(__file__).resolve().parent / "referencia_deriva.json"
    destino.write_text(json.dumps(referencia, indent=2), encoding="utf-8")
    print("\nReferencia guardada en", destino)


if __name__ == "__main__":
    main()
