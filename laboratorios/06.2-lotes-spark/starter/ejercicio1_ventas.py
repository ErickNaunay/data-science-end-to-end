"""Ejercicio 1: un job de Spark, de las tablas Gold a una OBT.

    python3 ejercicio1_ventas.py
    python3 ejercicio1_ventas.py --ui   # deja abierta la Spark UI (puerto 4040)

Corre sin errores y sin los TODO resueltos.
"""

import math
import os
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F
from pyspark.sql.types import DoubleType

# Los procesos de Python de Spark usan el mismo Python que este script.
os.environ["PYSPARK_PYTHON"] = sys.executable

spark = SparkSession.builder.appName("ventas").master("local[4]").config("spark.sql.shuffle.partitions", 8).getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# 200 000 ventas. La tienda 1 concentra el 60%.
ventas = spark.range(200_000).select(
    F.col("id").alias("venta_id"),
    F.when(F.col("id") % 10 < 6, 1).otherwise(F.col("id") % 20 + 1).cast("int").alias("tienda_id"),
    (F.col("id") * 7 % 50 + 1).cast("int").alias("producto_id"),
    (F.col("id") % 12 + 1).cast("int").alias("mes"),
    (F.col("id") * 13 % 5 + 1).cast("int").alias("cantidad"),
    F.round(F.col("id") * 37 % 9000 / 100 + 1, 2).alias("precio"),
)

print("\nPaso 1: transformaciones y acciones")
# Este contador suma 1 por cada fila que pasa por la funcion.
filas_procesadas = spark.sparkContext.accumulator(0)


@F.udf(DoubleType())
def calcular_monto(cantidad, precio):
    filas_procesadas.add(1)
    return round(cantidad * precio, 2)


con_monto = ventas.filter("cantidad > 1").withColumn("monto", calcular_monto("cantidad", "precio"))
print("Filas procesadas despues de declarar:", filas_procesadas.value)

# TODO 1: show y write son dos acciones, y cada una repite el plan desde la
# lectura. Agrega .cache() a con_monto para que la segunda lo reutilice.
resumen = con_monto.groupBy("mes").agg(F.sum("monto").alias("monto"))
resumen.orderBy("mes").show(3)
resumen.write.mode("overwrite").parquet("salida/resumen")
print(f"Filas procesadas despues de dos acciones: {filas_procesadas.value:,} para {con_monto.count():,} filas")

print("\nPaso 2: cuantos workers")


def workers_necesarios(particiones, segundos_por_task, minutos, cores_por_worker):
    """Un core corre una task a la vez y cada task procesa una particion."""
    # TODO 2: en ese tiempo cada core corre varias oleadas de tasks. Divide las
    # particiones para lo que un worker completo alcanza a procesar.
    return particiones


print("200 particiones, 45 s por task, 5 minutos, 4 cores:", workers_necesarios(200, 45, 5, 4), "workers")

print("\nPaso 3: particiones desbalanceadas")


def filas_por_particion(tabla):
    return [f["count"] for f in tabla.groupBy(F.spark_partition_id()).count().orderBy(F.desc("count")).collect()]


por_tienda = con_monto.repartition(8, "tienda_id")
print("Por tienda:       ", filas_por_particion(por_tienda))
# TODO 3: el job termina cuando termina la particion mas grande. Agrega a la
# clave una columna sal, con un numero del 0 al 63, para repartir la tienda 1.
con_sal = por_tienda
print("Con sal:          ", filas_por_particion(con_sal))

print("\nPaso 4: OBT con validacion de joins")
tiendas = spark.read.csv("gold/dim_tienda.csv", header=True, inferSchema=True)
productos = spark.read.csv("gold/dim_producto.csv", header=True, inferSchema=True)

print("Tiendas repetidas:", tiendas.groupBy("tienda_id").count().filter("count > 1").collect())
print("Ventas sin tienda:", con_monto.join(tiendas, "tienda_id", "left_anti").count())
# TODO 4: deja una fila por tienda_id antes del join. Vale la primera en orden
# alfabetico: groupBy("tienda_id") y F.min(F.struct("tienda", "ciudad")).

# Grano: una fila por venta. Las dimensiones son pequenas: broadcast las copia
# a cada worker y evita mover las ventas.
obt = con_monto.join(F.broadcast(tiendas), "tienda_id", "left").join(F.broadcast(productos), "producto_id", "left")

print("Filas antes y despues:", con_monto.count(), obt.count())
print("Ventas repetidas:", obt.count() - obt.select("venta_id").distinct().count())
print("Sin tienda o sin producto:", obt.filter("ciudad IS NULL OR categoria IS NULL").count())
print("Monto antes y despues:", con_monto.agg(F.round(F.sum("monto"), 2)).first()[0], obt.agg(F.round(F.sum("monto"), 2)).first()[0])

print("\nPaso 5: guardar")
# TODO 5: guarda la OBT en salida/obt como Parquet, en modo overwrite y con
# partitionBy("mes"). Una consulta de un mes lee una sola carpeta.

# La Spark UI vive mientras la sesion esta abierta. Con --ui el script espera
# antes de cerrarla, para mirar los jobs y los stages en el puerto 4040.
if "--ui" in sys.argv:
    input("\nSpark UI en http://localhost:4040 (pestana Ports). Enter para terminar. ")

spark.stop()
