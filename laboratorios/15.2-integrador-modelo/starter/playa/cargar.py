"""Paso 1: del archivo al warehouse.

    python cargar.py
"""

import duckdb

from comun import HOTEL, RUTA_DB

# EJERCICIO 2, PASO 1: deja en PERIODO la expresion SQL que da entrenamiento a las llegadas
# hasta 2016, validacion a las de enero a abril de 2017 y produccion a las de mayo en
# adelante.
PERIODO = "'entrenamiento'"

con = duckdb.connect(RUTA_DB)
con.execute("CREATE OR REPLACE TABLE reservas AS SELECT * FROM read_parquet('../reservas_hotel.parquet') WHERE hotel = ?", [HOTEL])
con.execute(f"""
    CREATE OR REPLACE VIEW reservas_modelo AS
    SELECT * REPLACE (coalesce(agent, 'sin agente') AS agent, coalesce(country, 'desconocido') AS country),
           stays_in_weekend_nights + stays_in_week_nights AS noches,
           month(arrival_date) AS mes,
           {PERIODO} AS periodo
    FROM reservas
""")
resumen = con.execute("""
    SELECT periodo, count(*) AS reservas, round(avg(is_canceled), 3) AS cancelaciones,
           min(arrival_date) AS desde, max(arrival_date) AS hasta
    FROM reservas_modelo GROUP BY periodo ORDER BY desde
""").df()
total, unicas = con.execute("SELECT count(*), count(DISTINCT id_reserva) FROM reservas").fetchone()
assert total == unicas, "hay reservas repetidas"
print(f"{HOTEL}: {total} reservas")
print(resumen.to_string(index=False))
con.close()
