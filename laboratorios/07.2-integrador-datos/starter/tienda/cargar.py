"""Valida las ventas de una fecha contra el contrato y las carga en raw.

    python3 cargar.py 2026-05-01
"""

import sys

import duckdb
import pandas as pd

CONTRATO = {"unidades": (1, 100, (1, 10)), "precio_usd": (0.01, 500, (2, 20))}  # minimo, maximo, promedio

fecha = sys.argv[1]
ventas = pd.read_json(f"lago/ventas/fecha={fecha}/datos.json", lines=True, dtype={"venta_id": str})
ventas["cliente_id"] = ventas.pop("cliente").str["id"]
ventas["fecha"] = fecha

for columna, (minimo, maximo, promedio) in CONTRATO.items():
    valores = ventas[columna]
    if not valores.between(minimo, maximo).all() or not promedio[0] <= valores.mean() <= promedio[1]:
        sys.exit(f"Contrato: {columna} fuera de lo acordado, promedio {valores.mean():.2f}")

con = duckdb.connect("tienda.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS raw")
con.execute("CREATE TABLE IF NOT EXISTS raw.ventas AS SELECT * FROM ventas LIMIT 0")
con.execute("CREATE OR REPLACE TABLE raw.clientes AS SELECT * FROM read_csv_auto('clientes.csv')")
con.execute("BEGIN")
# TODO 1: si la fecha se carga dos veces, las filas se duplican. Borrala antes
# de insertar.
con.execute("INSERT INTO raw.ventas SELECT * FROM ventas")
con.execute("COMMIT")
print(f"{fecha}: {len(ventas)} filas en raw.ventas")
con.close()
