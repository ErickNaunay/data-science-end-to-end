"""Ejercicio 3: consultas por columnas y eleccion de almacenamiento.

    python3 ejercicio3_consultas.py

La primera vez genera el historico, que ocupa unos 200 MB en CSV.
Al final dice OK o revisa por cada paso.
"""

import os
import time

import duckdb

con = duckdb.connect()

if not os.path.exists("lecturas.csv"):
    relleno = ", ".join(f"round(random() * 1000, 2) AS sensor_{i}" for i in range(26))
    con.execute(f"""
        COPY (
            SELECT DATE '2026-01-01' + CAST(i % 365 AS INTEGER) AS dia, i % 40 AS planta,
                   round(random() * 50, 2) AS consumo, {relleno}
            FROM range(1000000) t(i)
        ) TO 'lecturas.csv' (HEADER)
    """)


def medir(consulta):
    """El menor de tres tiempos, en segundos."""
    tiempos = []
    for _ in range(3):
        inicio = time.perf_counter()
        con.execute(consulta).fetchall()
        tiempos.append(time.perf_counter() - inicio)
    return min(tiempos)


# TODO 1: escribe lecturas.csv en lecturas.parquet con COPY.

# TODO 2: mide, en segundos, el consumo total por planta leyendo el CSV y
# leyendo el Parquet.
segundos_csv = None
segundos_parquet = None
print("CSV:", segundos_csv, " Parquet:", segundos_parquet)

# TODO 3: mide en el Parquet una consulta que lea todas las columnas:
# SELECT max(COLUMNS(*)).
segundos_todas = None
print("Parquet con todas las columnas:", segundos_todas)

# TODO 4: escribe donde guardarias cada conjunto: "lake", "warehouse" u
# "oltp" (una base de filas, como PostgreSQL).
destinos = {
    "audios de llamadas, para un modelo que todavia no existe": None,
    "ventas por region y mes, para el reporte de Finanzas": None,
    "saldo de cada cuenta, que cambia con cada compra": None,
    "eventos JSON cuya estructura cambia cada semana": None,
    "historial de pedidos con 80 columnas, para sumar 3 de ellas": None,
}


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


comprobar(1, os.path.exists("lecturas.parquet") and os.path.getsize("lecturas.parquet") < os.path.getsize("lecturas.csv"))
comprobar(2, segundos_parquet is not None and segundos_parquet < segundos_csv)
comprobar(3, segundos_todas is not None and segundos_todas > segundos_parquet)
comprobar(4, list(destinos.values()) == ["lake", "warehouse", "oltp", "lake", "warehouse"])
