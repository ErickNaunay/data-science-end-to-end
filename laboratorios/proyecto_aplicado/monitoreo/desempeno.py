"""Monitoreo de desempeño e indicadores tempranos para GrantMatch (laboratorios)."""
from pathlib import Path

import pandas as pd
from sklearn.metrics import average_precision_score, precision_score, recall_score

UMBRAL_OPERATIVO = 0.0741  # umbral de selección interna de la muestra funcional (Semana 11)
AP_REFERENCIA = 0.2731     # AP interna de la versión 1 en la muestra funcional


def resumen_proxy(predicciones, umbral=UMBRAL_OPERATIVO):
    """Métricas calculables el mismo día del lote, antes de que curación confirme vínculos."""
    df = predicciones.copy()
    df["semana"] = pd.to_datetime(df["momento"]).dt.to_period("W").dt.start_time.dt.date
    df["recomendado"] = (df["probabilidad_vinculo"] >= umbral).astype(int)
    return df.groupby(["semana", "version_modelo"]).agg(
        pares=("id_prediccion", "count"),
        tasa_recomendacion=("recomendado", "mean"),
        prob_media=("probabilidad_vinculo", "mean"),
    ).round(4)


def desempeno_confirmado(predicciones, etiquetas, umbral=UMBRAL_OPERATIVO):
    """Une predicciones con vínculos confirmados por curación y calcula AP, recall y precisión."""
    unidos = pd.merge(predicciones, etiquetas, on="id_prediccion")
    if unidos.empty:
        return pd.DataFrame(columns=["pares", "positivos", "ap", "recall", "precision"])
    unidos["semana"] = pd.to_datetime(unidos["momento"]).dt.to_period("W").dt.start_time.dt.date
    filas = []
    for (semana, version), grupo in unidos.groupby(["semana", "version_modelo"]):
        y_true = grupo["label"].astype(int)
        y_prob = grupo["probabilidad_vinculo"].astype(float)
        y_pred = (y_prob >= umbral).astype(int)
        ap = average_precision_score(y_true, y_prob) if y_true.nunique() > 1 else float("nan")
        filas.append({
            "semana": semana,
            "version_modelo": version,
            "pares": len(grupo),
            "positivos": int(y_true.sum()),
            "ap": round(float(ap), 4) if pd.notna(ap) else float("nan"),
            "recall": round(float(recall_score(y_true, y_pred, zero_division=0)), 4),
            "precision": round(float(precision_score(y_true, y_pred, zero_division=0)), 4),
        })
    return pd.DataFrame(filas).set_index(["semana", "version_modelo"])


if __name__ == "__main__":
    carpeta = Path(__file__).resolve().parent
    ruta_pred = carpeta / "predicciones.jsonl"
    ruta_real = carpeta / "etiquetas_confirmadas.csv"
    if not ruta_pred.is_file():
        print("Sin predicciones.jsonl todavía; ejecuta el servicio o un lote para generarlo.")
    else:
        pred = pd.read_json(ruta_pred, lines=True)
        print("Indicadores tempranos (sin esperar etiquetas):")
        print(resumen_proxy(pred).to_string())
        if ruta_real.is_file():
            etiquetas = pd.read_csv(ruta_real)
            print("\nDesempeño con vínculos confirmados:")
            print(desempeno_confirmado(pred, etiquetas).to_string())
        else:
            print("\nSin etiquetas_confirmadas.csv todavía; se muestran solo indicadores tempranos.")
