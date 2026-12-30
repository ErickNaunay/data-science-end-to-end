"""Une los viajes con el barrio de origen y de destino, con Spark.

    python3 obt.py
"""

import os
import sys

import duckdb
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

con = duckdb.connect("bicicletas.duckdb", read_only=True)
os.makedirs("salida/gold", exist_ok=True)
for tabla in ("fct_viajes", "dim_estacion"):
    con.execute(f"COPY {tabla} TO 'salida/gold/{tabla}.parquet' (FORMAT parquet)")
con.close()

os.environ["PYSPARK_PYTHON"] = sys.executable
spark = SparkSession.builder.appName("obt").master("local[2]").config("spark.sql.shuffle.partitions", 4).getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
viajes = spark.read.parquet("salida/gold/fct_viajes.parquet")
estaciones = spark.read.parquet("salida/gold/dim_estacion.parquet")

# TODO 7 (ejercicio 3): construye obt con las columnas de viajes, barrio_origen y
# barrio_destino. Son dos joins con la misma dimension. Si el numero de filas o
# de viaje_id distintos cambia, termina con sys.exit. Guarda en salida/obt, como
# Parquet y particionada por fecha.
print("Falta el TODO 7")
spark.stop()
