"""Ejercicio 3: de un star schema a una OBT.

    python3 ejercicio3_obt.py

Las tablas de biblioteca/ son las del ejercicio 3 de la clase 06.1, con dos
problemas nuevos en las dimensiones. Al final dice OK o revisa por cada paso.
"""

import os
import sys

from pyspark.sql import SparkSession
from pyspark.sql import functions as F

# Los procesos de Python de Spark usan el mismo Python que este script.
os.environ["PYSPARK_PYTHON"] = sys.executable

spark = SparkSession.builder.appName("biblioteca").master("local[4]").config("spark.sql.shuffle.partitions", 8).getOrCreate()
spark.sparkContext.setLogLevel("ERROR")


def leer(nombre):
    return spark.read.csv(f"biblioteca/{nombre}.csv", header=True, inferSchema=True)


prestamos, socios, libros = leer("fct_prestamos"), leer("dim_socio"), leer("dim_libro")
print("Prestamos:", prestamos.count(), " Socios:", socios.count(), " Libros:", libros.count())

# TODO 1: deja en socios_repetidos la lista de socio_id que aparecen mas de una
# vez, y en prestamos_sin_libro cuantos prestamos no tienen su libro en la
# dimension (join de tipo left_anti).
socios_repetidos = None
prestamos_sin_libro = None
print("Socios repetidos:", socios_repetidos, " Prestamos sin libro:", prestamos_sin_libro)

# TODO 2: deja una fila por socio en socios_unicos. Para los repetidos, vale la
# primera en orden alfabetico de ciudad.
socios_unicos = socios

# TODO 3: construye obt con una fila por prestamo, uniendo las dos dimensiones
# sin perder prestamos. Agrega la columna devolvio_tarde: 1 si dias_atraso es
# mayor que 0 y 0 si no.
obt = prestamos

# TODO 4: escribe las tres comprobaciones del join, cada una con True o False:
# mismas_filas, sin_repetidos (prestamo_id) y misma_multa (la suma de multa_usd
# no cambia; compara redondeando a 2 decimales).
validacion = {"mismas_filas": None, "sin_repetidos": None, "misma_multa": None}
print(validacion)

# TODO 5: guarda la OBT en salida/obt_prestamos como Parquet, en modo overwrite
# y con partitionBy("genero").


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


comprobar(1, socios_repetidos == [12, 33] and prestamos_sin_libro == prestamos.filter("libro_id = 30").count())
comprobar(2, socios_unicos.count() == socios.select("socio_id").distinct().count())
comprobar(3, obt.count() == 300 and {"ciudad", "genero", "devolvio_tarde"} <= set(obt.columns))
comprobar(4, set(validacion.values()) == {True})
comprobar(5, os.path.exists("salida/obt_prestamos/_SUCCESS") and any(c.startswith("genero=") for c in os.listdir("salida/obt_prestamos")))
spark.stop()
