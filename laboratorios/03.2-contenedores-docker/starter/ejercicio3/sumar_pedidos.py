"""Suma los pedidos de los archivos que todavia no proceso. Anota en estado/
los que ya leyo, para no contarlos dos veces."""

import csv
from pathlib import Path

DATOS = Path("datos")
ESTADO = Path("estado/procesados.csv")
SALIDA = Path("salida/total.txt")

if __name__ == "__main__":
    ESTADO.parent.mkdir(exist_ok=True)
    SALIDA.parent.mkdir(exist_ok=True)
    procesados = {}
    if ESTADO.exists():
        with open(ESTADO) as archivo:
            procesados = {f["archivo"]: float(f["monto"]) for f in csv.DictReader(archivo)}

    nuevos = [ruta for ruta in sorted(DATOS.glob("pedidos-*.csv")) if ruta.name not in procesados]
    for ruta in nuevos:
        with open(ruta) as archivo:
            procesados[ruta.name] = sum(float(f["monto"]) for f in csv.DictReader(archivo))

    with open(ESTADO, "w", newline="") as archivo:
        escritor = csv.writer(archivo)
        escritor.writerow(["archivo", "monto"])
        escritor.writerows(procesados.items())
    SALIDA.write_text(f"{sum(procesados.values()):.2f}\n")
    print(f"Archivos nuevos: {len(nuevos)}. Archivos en total: {len(procesados)}. Monto: {SALIDA.read_text().strip()}")
