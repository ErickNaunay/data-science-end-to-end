"""Carga en Snowflake la tabla ventas que construyo el ejercicio 1.

    pip install "snowflake-connector-python[pandas]==3.12.4"
    set -a; source .env; set +a
    python3 cargar_snowflake.py

Las credenciales llegan de .env, que no se sube al repositorio.
"""

import os
import sys

import duckdb

try:
    import snowflake.connector
    from snowflake.connector.pandas_tools import write_pandas
except ImportError:
    sys.exit('Falta el conector. Instalalo con: pip install "snowflake-connector-python[pandas]==3.12.4"')

faltan = [v for v in ("SNOWFLAKE_ACCOUNT", "SNOWFLAKE_USER", "SNOWFLAKE_PASSWORD") if not os.environ.get(v)]
if faltan:
    sys.exit(f"Faltan {', '.join(faltan)}. Completa .env y cargalo con: set -a; source .env; set +a")
if not os.path.exists("almacen.duckdb"):
    sys.exit("No existe almacen.duckdb. Corre antes python3 ejercicio1_pedidos.py en esta carpeta.")

opciones = {
    "account": os.environ["SNOWFLAKE_ACCOUNT"],
    "user": os.environ["SNOWFLAKE_USER"],
    "password": os.environ["SNOWFLAKE_PASSWORD"],
}
# Si tu usuario tiene doble factor, escribe el codigo de tu app en la variable
# SNOWFLAKE_PASSCODE justo antes de correr.
if os.environ.get("SNOWFLAKE_PASSCODE"):
    opciones |= {"authenticator": "username_password_mfa", "passcode": os.environ["SNOWFLAKE_PASSCODE"]}

ventas = duckdb.connect("almacen.duckdb", read_only=True).execute("SELECT * FROM ventas").df()
ventas.columns = [columna.upper() for columna in ventas.columns]

with snowflake.connector.connect(**opciones) as conexion:
    cursor = conexion.cursor()
    cursor.execute("CREATE WAREHOUSE IF NOT EXISTS CURSO_WH WAREHOUSE_SIZE = XSMALL AUTO_SUSPEND = 60")
    cursor.execute("CREATE DATABASE IF NOT EXISTS CURSO")
    cursor.execute("CREATE SCHEMA IF NOT EXISTS CURSO.RAW")
    cursor.execute("USE WAREHOUSE CURSO_WH")
    cursor.execute("USE SCHEMA CURSO.RAW")
    write_pandas(conexion, ventas, "VENTAS", auto_create_table=True, overwrite=True, use_logical_type=True)
    for fila in cursor.execute("SELECT canal, count(*), round(sum(cantidad * precio_usd), 2) FROM VENTAS GROUP BY canal"):
        print(fila)
