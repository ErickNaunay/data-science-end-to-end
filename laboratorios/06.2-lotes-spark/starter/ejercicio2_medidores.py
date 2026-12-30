"""Ejercicio 2: lecturas de medidores de agua.

    python3 ejercicio2_medidores.py

Al final dice OK o revisa por cada paso.
"""

import math
import os
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType

# Los procesos de Python de Spark usan el mismo Python que este script.
os.environ["PYSPARK_PYTHON"] = sys.executable

spark = SparkSession.builder.appName("medidores").master("local[4]").config("spark.sql.shuffle.partitions", 8).getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

lecturas = spark.range(120_000).select(
    F.col("id").alias("lectura_id"),
    F.when(F.col("id") % 10 < 7, "norte").when(F.col("id") % 10 < 9, "sur").otherwise("centro").alias("zona"),
    F.round(F.col("id") * 31 % 5000 / 100 - 2, 2).alias("litros"),
)
filas_procesadas = spark.sparkContext.accumulator(0)


@F.udf(DoubleType())
def a_metros_cubicos(litros):
    filas_procesadas.add(1)
    return litros / 1000


# TODO 1: quita las lecturas con litros negativos y agrega la columna m3 con la
# funcion a_metros_cubicos. Hazlo de forma que las dos acciones de abajo no
# repitan el calculo.
validas = lecturas
total_validas = validas.count()

# TODO 2: consumo total (consumo_m3) y numero de lecturas (lecturas) por zona.
por_zona = None
if por_zona is not None:
    por_zona.show()
print("Filas validas:", total_validas, " procesadas:", filas_procesadas.value)

# TODO 3: guarda por_zona en salida/zonas como Parquet, en modo overwrite.

# TODO 4: un job tiene 360 particiones y cada task tarda 20 segundos. Cada worker
# tiene 8 cores. Deja en workers cuantos hacen falta para terminar en 3 minutos.
workers = None
print("Workers:", workers)

# TODO 5: en ese job, una particion tarda 6 minutos. Escribe True si agregar
# workers alcanza para terminar en 3 minutos y False si no. Despues deja en
# balanceada una version de validas en 8 particiones donde ninguna tenga mas del
# 20% de las filas.
alcanza_con_mas_workers = None
balanceada = validas.repartition(8, "zona")
filas = [f["count"] for f in balanceada.groupBy(F.spark_partition_id()).count().collect()]
print("Filas por particion:", sorted(filas, reverse=True))


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


esperadas = lecturas.filter("litros >= 0").count()
comprobar(1, total_validas == esperadas and filas_procesadas.value == esperadas)
comprobar(2, por_zona is not None and {"zona", "consumo_m3", "lecturas"} == set(por_zona.columns) and por_zona.count() == 3)
comprobar(3, os.path.exists("salida/zonas/_SUCCESS"))
comprobar(4, workers == 5)
comprobar(5, alcanza_con_mas_workers is False and max(filas) <= 0.2 * sum(filas))
spark.stop()
