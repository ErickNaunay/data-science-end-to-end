"""Valida los viajes de una fecha y los carga en raw.viajes.

    python3 cargar.py 2026-05-01
"""

import sys

import duckdb
import pandas as pd

fecha = sys.argv[1]
viajes = pd.read_json(f"lago/viajes/fecha={fecha}/datos.json", lines=True, dtype={"viaje_id": str})
viajes["estacion_origen"] = viajes["estacion"].str["origen"]
viajes["estacion_destino"] = viajes["estacion"].str["destino"]
viajes["tipo_usuario"] = viajes["usuario"].str["tipo"]
viajes = viajes.drop(columns=["estacion", "usuario"])
viajes["fecha"] = fecha

# TODO 6 (ejercicio 3): el contrato dice que duracion llega en segundos, entre
# 60 y 7200, con un promedio entre 300 y 2400. Si no se cumple, termina con
# sys.exit("Contrato: ...") antes de tocar la base.

con = duckdb.connect("bicicletas.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS raw")
con.execute("CREATE TABLE IF NOT EXISTS raw.viajes AS SELECT * FROM viajes LIMIT 0")
con.execute("CREATE OR REPLACE TABLE raw.estaciones AS SELECT * FROM read_csv_auto('estaciones.csv')")
# TODO 2: carga la fecha de forma que se pueda repetir sin duplicar filas.
con.execute("INSERT INTO raw.viajes SELECT * FROM viajes")
print(f"{fecha}: {len(viajes)} filas en raw.viajes")
con.close()
