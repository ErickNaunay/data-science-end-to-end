import csv
import os

import psycopg2

if __name__ == "__main__":
    conexion = psycopg2.connect(
        host=os.environ["DB_HOST"],
        port=os.environ["DB_PORT"],
        dbname="tienda",
        user="tienda",
        password=os.environ["DB_PASSWORD"],
    )
    with open("ventas.csv") as archivo:
        filas = [(f["venta_id"], f["producto"], f["monto"]) for f in csv.DictReader(archivo)]
    with conexion, conexion.cursor() as cursor:
        cursor.execute("CREATE TABLE IF NOT EXISTS ventas (venta_id int PRIMARY KEY, producto text, monto numeric)")
        cursor.executemany("INSERT INTO ventas VALUES (%s, %s, %s) ON CONFLICT (venta_id) DO NOTHING", filas)
        cursor.execute("SELECT count(*) FROM ventas")
        print("Filas en la tabla ventas:", cursor.fetchone()[0])
    conexion.close()
