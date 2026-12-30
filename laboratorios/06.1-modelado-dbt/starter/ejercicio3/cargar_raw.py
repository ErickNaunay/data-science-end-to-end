"""Carga los CSV en el esquema raw de biblioteca.duckdb. Correlo una vez, antes de dbt."""

import duckdb

con = duckdb.connect("biblioteca.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS raw")
for tabla in "socios libros prestamos".split():
    con.execute(f"CREATE OR REPLACE TABLE raw.{tabla} AS SELECT * FROM read_csv_auto('{tabla}.csv')")
    print(tabla, con.execute(f"SELECT count(*) FROM raw.{tabla}").fetchone()[0], "filas")
con.close()
