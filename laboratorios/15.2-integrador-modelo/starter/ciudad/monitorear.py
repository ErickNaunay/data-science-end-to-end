"""Paso 4: mide el champion mes a mes en produccion y decide.

    python monitorear.py              tabla, error por grupo y grafico
    python monitorear.py rollback     vuelve a la version anterior
"""

import sys

import matplotlib
import mlflow
import numpy as np
import pandas as pd
from mlflow import MlflowClient

from comun import MODELO, costo, leer
from puntuar import champion

matplotlib.use("Agg")
import matplotlib.pyplot as plt

CAIDA_RECALL = 0.85
cliente = MlflowClient()


def psi(referencia, actual):
    """PSI de lead_time contra el mismo mes del ano anterior. Contra todo el ano, el verano
    pareceria deriva."""
    cortes = np.quantile(referencia, np.linspace(0, 1, 11))
    cortes[0], cortes[-1] = -np.inf, np.inf
    r, a = [np.clip(np.histogram(x, bins=np.unique(cortes))[0] / len(x), 0.0001, None) for x in (referencia, actual)]
    return float(((a - r) * np.log(a / r)).sum())


def umbral_psi(referencia, n):
    """Percentil 99 del PSI de 300 muestras de n reservas de la propia referencia, como en la
    14.1. Es lo que sube el PSI sin que nada cambie."""
    # Con reemplazo, porque el mes puede tener mas reservas que la referencia.
    return float(np.percentile([psi(referencia, referencia.sample(n, replace=True, random_state=i)) for i in range(300)], 99))


def decidir(resumen, recall_validacion):
    """retirar: cuesta igual o mas que no usarlo. ajustar: cayo el recall. El PSI no decide."""
    retirar = resumen["costo_modelo"] >= resumen["costo_sin_modelo"]
    ajustar = resumen["recall"] < CAIDA_RECALL * recall_validacion
    return np.where(retirar, "retirar", np.where(ajustar, "ajustar", "mantener")).tolist()


def reubicados(puntuadas):
    """De quienes llegaron, a que proporcion se reubico: huespedes de Portugal y del resto."""
    # TODO 5: usa solo las reservas que no se cancelaron. A una reserva cancelada no se la
    # puede reubicar.
    llegaron = puntuadas
    portugal = llegaron["country"] == "PRT"
    return round(float(llegaron.loc[portugal, "revender"].mean()), 3), round(float(llegaron.loc[~portugal, "revender"].mean()), 3)


def rollback():
    """El champion vuelve a la version anterior. Los siguientes lotes ya salen con ella."""
    anterior = cliente.get_model_version_by_alias(MODELO, "anterior").version
    cliente.set_registered_model_alias(MODELO, "champion", anterior)
    return int(anterior)


if __name__ == "__main__":
    if sys.argv[1:] == ["rollback"]:
        print("Champion: version", rollback())
        raise SystemExit
    modelo, umbral, version = champion()
    recall_validacion = mlflow.get_run(cliente.get_model_version(MODELO, version).run_id).data.metrics["recall_validacion"]
    historia, produccion = leer("entrenamiento"), leer("produccion")
    produccion["probabilidad"] = modelo.predict_proba(produccion)[:, 1]
    produccion["revender"] = produccion["probabilidad"] >= umbral

    filas = []
    for mes, d in produccion.groupby("mes"):
        fecha = pd.to_datetime(historia["arrival_date"])
        referencia = historia[(historia["mes"] == mes) & (fecha.dt.year == 2016)]
        cancelo = d["is_canceled"] == 1
        filas.append({
            "mes": f"2017-{mes:02d}", "reservas": len(d), "recall": round(d.loc[cancelo, "revender"].mean(), 3),
            "costo_modelo": int(costo(cancelo, d["probabilidad"], umbral).sum()), "costo_sin_modelo": int(cancelo.sum() * 100),
            "psi": round(psi(referencia["lead_time"], d["lead_time"]), 3),
            "umbral_psi": round(umbral_psi(referencia["lead_time"], len(d)), 3),
        })
    resumen = pd.DataFrame(filas)
    # La alerta de deriva se informa, pero no decide: si el recall se sostiene, solo se vigila.
    resumen["alerta_psi"] = resumen["psi"] > resumen["umbral_psi"]
    resumen["decision"] = decidir(resumen, recall_validacion)
    resumen.to_csv("monitoreo.csv", index=False)
    print(f"Version {version}, umbral {umbral}, recall en validacion {recall_validacion:.2f}")
    print(resumen.to_string(index=False))
    print("Reubicados entre quienes llegaron (Portugal, resto):", reubicados(produccion))
    print("Ahorro de mayo a agosto:", int((resumen["costo_sin_modelo"] - resumen["costo_modelo"]).sum()), "euros")

    figura, eje = plt.subplots(figsize=(6, 3.2))
    resumen.plot(x="mes", y=["costo_sin_modelo", "costo_modelo"], kind="bar", ax=eje, rot=0, color=["lightgray", "tab:blue"])
    eje.set_ylabel("euros")
    figura.savefig("costo.png", dpi=150, bbox_inches="tight")
