import csv
import sys
from datetime import datetime
from pathlib import Path

import lightgbm as lgb
import pandas as pd

ENTRADA = Path("datos/ventas.csv")
MODELO = Path("salida/modelo.txt")
HISTORIAL = Path("historial/corridas.csv")

if __name__ == "__main__":
    print("Python", sys.version.split()[0], "| lightgbm", lgb.__version__)
    ventas = pd.read_csv(ENTRADA)
    entrenamiento, prueba = ventas.iloc[:340], ventas.iloc[340:]
    columnas = ["dia_semana", "promocion", "precio"]

    modelo = lgb.LGBMRegressor(n_estimators=60, random_state=42, verbose=-1)
    modelo.fit(entrenamiento[columnas], entrenamiento["unidades"])
    mae = (modelo.predict(prueba[columnas]) - prueba["unidades"]).abs().mean()
    print(f"MAE en prueba: {mae:.2f} unidades")

    MODELO.parent.mkdir(exist_ok=True)
    modelo.booster_.save_model(str(MODELO))

    HISTORIAL.parent.mkdir(exist_ok=True)
    nuevo = not HISTORIAL.exists()
    with open(HISTORIAL, "a", newline="") as archivo:
        escritor = csv.writer(archivo)
        if nuevo:
            escritor.writerow(["fecha", "mae"])
        escritor.writerow([datetime.now().isoformat(timespec="seconds"), round(mae, 4)])
    corridas = len(HISTORIAL.read_text().splitlines()) - 1
    print(f"Modelo en {MODELO}. Corridas en el historial: {corridas}")
