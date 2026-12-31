"""Ejercicio 2: reservas de hoteles, del JSON crudo a una tabla.

    python3 ejercicio2_reservas.py

Al final dice OK o revisa por cada paso.
"""

import duckdb

con = duckdb.connect("hoteles.duckdb")
LAGO = "lago/reservas/*/reservas.json"

print(con.execute(f"SELECT * FROM read_json_auto('{LAGO}', hive_partitioning = true) LIMIT 2").df().to_string())

# TODO 1: crea la tabla noches, con una fila por noche: reserva_id, mes, origen,
# hotel_id, pais y la noche con su tarifa.

# TODO 2: crea la tabla tarifas a partir de noches, con la columna tarifa_usd.
# La agencia envia centavos y las reservas directas dolares.

# TODO 3: deja en por_origen la tarifa promedio en dolares de cada origen, con
# las columnas origen y tarifa_promedio. Si la unidad quedo bien, se parecen.
por_origen = None
print(por_origen)

# TODO 4: carga hoteles.csv en la tabla hoteles. Deja en por_ciudad las columnas
# ciudad, noches (cuantas) y monto (suma de tarifa_usd). Las noches de hoteles que no
# estan en el catalogo van en 'sin registrar'.
por_ciudad = None
print(por_ciudad)

# TODO 5: deja en noches_sin_hotel cuantas noches quedarian fuera con un JOIN
# comun.
noches_sin_hotel = None
print("Noches sin hotel en el catalogo:", noches_sin_hotel)


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


def valor(consulta):
    try:
        return con.execute(consulta).fetchone()[0]
    except duckdb.Error:
        return None


esperadas = valor(f"SELECT sum(len(noches)) FROM read_json_auto('{LAGO}')")
comprobar(1, valor("SELECT count(*) FROM noches") == esperadas)
comprobar(2, (valor("SELECT max(tarifa_usd) FROM tarifas") or 1e9) <= 160)
promedios = None if por_origen is None else dict(zip(por_origen["origen"], por_origen["tarifa_promedio"]))
reales = {o: round(t, 2) for o, t in con.execute("SELECT origen, avg(tarifa_usd) FROM tarifas GROUP BY origen").fetchall()} if valor("SELECT count(*) FROM tarifas") else {}
comprobar(3, promedios is not None and promedios == reales and len(reales) == 2 and max(reales.values()) < 2 * min(reales.values()))
comprobar(4, por_ciudad is not None and por_ciudad["noches"].sum() == esperadas and "sin registrar" in set(por_ciudad["ciudad"]))
comprobar(5, noches_sin_hotel == valor(f"SELECT sum(len(noches)) FROM read_json_auto('{LAGO}') WHERE hotel.id = 9"))
con.close()
