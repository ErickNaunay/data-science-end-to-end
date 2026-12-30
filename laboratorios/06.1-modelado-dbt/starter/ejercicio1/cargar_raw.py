"""Carga los CSV en el esquema raw de tienda.duckdb. Correlo una vez, antes de dbt."""

import duckdb

con = duckdb.connect("tienda.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS raw")
for tabla in "clientes direcciones productos pedidos lineas".split():
    con.execute(f"CREATE OR REPLACE TABLE raw.{tabla} AS SELECT * FROM read_csv_auto('{tabla}.csv')")
    print(tabla, con.execute(f"SELECT count(*) FROM raw.{tabla}").fetchone()[0], "filas")
con.close()
