"""Carga en la base las ventas de una fecha.

    python ingesta_ventas.py acceso
    python ingesta_ventas.py cargar 2026-12-28
    python ingesta_ventas.py validar 2026-12-28
"""

import os
import sys
from datetime import date

import psycopg2

from fuente import comprobar_acceso, consultar


def conectar():
    return psycopg2.connect(host="almacen", dbname="almacen", user="almacen", password=os.environ["ALMACEN_CLAVE"])


def cargar(fecha):
    filas = consultar(fecha)
    conexion = conectar()
    with conexion, conexion.cursor() as cursor:
        cursor.execute("CREATE TABLE IF NOT EXISTS ventas (fecha date, producto text, unidades int)")
        # TODO 3: si esta fecha se carga dos veces, las filas se duplican.
        # Borra las filas de la fecha antes de insertar. Va en la misma
        # transaccion: si el INSERT falla, el DELETE se deshace.
        cursor.executemany("INSERT INTO ventas VALUES (%s, %s, %s)", filas)
    print(f"{len(filas)} filas cargadas para {fecha}")


def validar(fecha):
    conexion = conectar()
    with conexion, conexion.cursor() as cursor:
        cursor.execute("SELECT count(*), count(DISTINCT producto) FROM ventas WHERE fecha = %s", (fecha,))
        filas, productos = cursor.fetchone()
    print(f"{fecha}: {filas} filas, {productos} productos")
    if filas == 0 or filas != productos:
        sys.exit("La fecha esta vacia o tiene filas repetidas")


if __name__ == "__main__":
    paso = sys.argv[1]
    # Kestra entrega la fecha con hora: 2026-12-28T06:00:00Z.
    fecha = sys.argv[2][:10] if len(sys.argv) > 2 else date.today().isoformat()
    if paso == "acceso":
        comprobar_acceso("tienda")
        print("Acceso correcto")
    elif paso == "cargar":
        cargar(fecha)
    elif paso == "validar":
        validar(fecha)
