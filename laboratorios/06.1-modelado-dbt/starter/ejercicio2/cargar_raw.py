"""Carga los CSV en el esquema raw de clinica.duckdb. Correlo una vez, antes de dbt."""

import duckdb

con = duckdb.connect("clinica.duckdb")
con.execute("CREATE SCHEMA IF NOT EXISTS raw")
for tabla in "pacientes citas pagos".split():
    # La fecha se guarda como texto, tal como llega. Bronze la convierte.
    tipos = ", types = {'fecha': 'VARCHAR'}" if tabla == "citas" else ""
    con.execute(f"CREATE OR REPLACE TABLE raw.{tabla} AS SELECT * FROM read_csv_auto('{tabla}.csv'{tipos})")
    print(tabla, con.execute(f"SELECT count(*) FROM raw.{tabla}").fetchone()[0], "filas")
con.close()
