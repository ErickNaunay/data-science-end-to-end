"""Une las tablas Gold en una OBT con Spark y valida los joins.

    python3 obt.py
"""

import os
import sys

import duckdb
from pyspark.sql import SparkSession
from pyspark.sql import functions as F

con = duckdb.connect("tienda.duckdb", read_only=True)
os.makedirs("salida/gold", exist_ok=True)
for tabla in ("fct_ventas", "dim_cliente"):
    con.execute(f"COPY {tabla} TO 'salida/gold/{tabla}.parquet' (FORMAT parquet)")
con.close()

os.environ["PYSPARK_PYTHON"] = sys.executable
spark = SparkSession.builder.appName("obt").master("local[2]").config("spark.sql.shuffle.partitions", 4).getOrCreate()
spark.sparkContext.setLogLevel("ERROR")
hechos = spark.read.parquet("salida/gold/fct_ventas.parquet")
obt = hechos.join(F.broadcast(spark.read.parquet("salida/gold/dim_cliente.parquet")), "cliente_id", "left").cache()

filas, unicas = obt.count(), obt.select("venta_id").distinct().count()
if not filas == unicas == hechos.count():
    sys.exit(f"La OBT tiene {filas} filas y {unicas} ventas distintas")
obt.write.mode("overwrite").partitionBy("fecha").parquet("salida/obt")
print(f"OBT: {filas} filas, {obt.agg(F.round(F.sum('monto_usd'), 2)).first()[0]} dolares")
spark.stop()
