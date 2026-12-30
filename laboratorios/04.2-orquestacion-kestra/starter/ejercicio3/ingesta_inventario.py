"""Carga en la base el conteo semanal de una bodega.

    python ingesta_inventario.py 2026-12-28
"""

import os
import sys

import psycopg2

from fuente import consultar

if __name__ == "__main__":
    fecha = sys.argv[1][:10]
    filas = consultar(fecha)
    conexion = psycopg2.connect(host="almacen", dbname="almacen", user="almacen", password=os.environ["ALMACEN_CLAVE"])
    with conexion, conexion.cursor() as cursor:
        cursor.execute("CREATE TABLE IF NOT EXISTS inventario (fecha date, articulo text, cantidad int)")
        # TODO 1: haz que la carga se pueda repetir sin duplicar filas.
        cursor.executemany("INSERT INTO inventario VALUES (%s, %s, %s)", filas)
    print(f"{len(filas)} filas cargadas para {fecha}")
