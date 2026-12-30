"""Ejercicio 1: de los pedidos crudos del lake a una tabla del warehouse.

    python3 ejercicio1_pedidos.py

Corre sin errores y sin los TODO resueltos, con resultados equivocados.
"""

import os
import time

import duckdb

con = duckdb.connect("almacen.duckdb")
LAGO = "lago/pedidos/*/pedidos.json"

print("Paso 1: el lake, sin transformar")
# Cada archivo guarda los pedidos como llegaron. La carpeta trae la fecha y
# DuckDB la lee como una columna mas (hive_partitioning).
print(con.execute(f"SELECT * FROM read_json_auto('{LAGO}', hive_partitioning = true) LIMIT 3").df().to_string())

print("\nPaso 2: del JSON a una tabla")
# TODO 1: los productos vienen en una lista, items. Con unnest(items) sale una
# fila por producto. Esta consulta solo toma el primero de cada pedido.
con.execute(f"""
    CREATE OR REPLACE TABLE pedidos AS
    SELECT pedido_id, fecha, canal, moneda, cliente.id AS cliente_id, items[1] AS item
    FROM read_json_auto('{LAGO}', hive_partitioning = true)
""")
print("Filas:", con.execute("SELECT count(*) FROM pedidos").fetchone()[0])

print("\nPaso 3: unidades")
# TODO 2: la web envia centavos y las tiendas dolares. Divide para 100 cuando
# moneda sea 'centavos'.
con.execute("""
    CREATE OR REPLACE TABLE ventas AS
    SELECT pedido_id, fecha, canal, cliente_id, item.producto AS producto, item.cantidad AS cantidad,
           item.precio AS precio_usd
    FROM pedidos
""")
print(con.execute("""
    SELECT canal, count(*) AS filas, round(avg(precio_usd), 2) AS precio_promedio
    FROM ventas GROUP BY canal ORDER BY canal
""").df().to_string(index=False))

print("\nPaso 4: ventas por ciudad")
con.execute("CREATE OR REPLACE TABLE clientes AS SELECT * FROM read_csv_auto('clientes.csv')")
# TODO 3: JOIN descarta las ventas de clientes que no estan en la tabla, sin
# avisar. Usa LEFT JOIN y muestra 'sin registrar' con coalesce.
por_ciudad = con.execute("""
    SELECT c.ciudad AS ciudad, count(*) AS filas, round(sum(v.cantidad * v.precio_usd), 2) AS monto
    FROM ventas v JOIN clientes c ON v.cliente_id = c.cliente_id
    GROUP BY 1 ORDER BY monto DESC
""").df()
print(por_ciudad.to_string(index=False))
print("Filas en la consulta:", por_ciudad["filas"].sum(), "de", con.execute("SELECT count(*) FROM ventas").fetchone()[0])

print("\nPaso 5: almacenamiento por filas y por columnas")
# Una tabla de 1 millon de filas y 30 columnas, en CSV y en Parquet.
relleno = ", ".join(f"round(random() * 1000, 2) AS medida_{i}" for i in range(27))
con.execute(f"""
    CREATE OR REPLACE TEMP TABLE historico AS
    SELECT i % 24 AS mes, ['Quito', 'Guayaquil', 'Cuenca'][1 + i % 3] AS ciudad, round(random() * 100, 2) AS monto, {relleno}
    FROM range(1000000) t(i)
""")
con.execute("COPY historico TO 'historico.csv' (HEADER)")
con.execute("COPY historico TO 'historico.parquet' (FORMAT parquet)")


def medir(consulta):
    inicio = time.perf_counter()
    con.execute(consulta).fetchall()
    return time.perf_counter() - inicio


# TODO 4: la consulta usa tres columnas de las 30. Cambia el origen por
# read_parquet('historico.parquet') y compara el tiempo con el del CSV.
CONSULTA = "SELECT ciudad, mes, sum(monto) FROM {} GROUP BY ciudad, mes"
ORIGEN = "read_csv_auto('historico.csv')"
CSV = "read_csv_auto('historico.csv')"
for nombre, origen in [("CSV", CSV), ("ORIGEN", ORIGEN)]:
    archivo = origen.split("'")[1]
    print(f"{nombre:7s} {archivo:18s} {os.path.getsize(archivo) / 1e6:5.0f} MB   {medir(CONSULTA.format(origen)):.3f} s")

# Leer todas las columnas quita la ventaja.
print(f"Todas las columnas: {medir(f'SELECT max(COLUMNS(*)) FROM {ORIGEN}'):.3f} s")

print("\nPaso 6: donde guardar cada cosa")
# TODO 5: escribe "lake", "warehouse" u "oltp" (una base de filas, como
# PostgreSQL).
destinos = {
    "pedidos JSON como llegan de la web": None,
    "tabla ventas, para los reportes de cada semana": None,
    "carrito de compras de cada cliente conectado": None,
}
for conjunto, destino in destinos.items():
    print(f"- {conjunto}: {destino}")

con.close()
