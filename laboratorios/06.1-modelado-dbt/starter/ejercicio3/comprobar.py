"""Comprobacion del ejercicio 3. Correla despues de dbt build:

    python3 comprobar.py

No la modifiques.
"""

import json

import duckdb

con = duckdb.connect("biblioteca.duckdb", read_only=True)
manifiesto = json.load(open("target/manifest.json"))
resultados = json.load(open("target/run_results.json"))["results"]
bien = {r["unique_id"] for r in resultados if r["status"] in ("pass", "success")}
pruebas = {
    (n["test_metadata"]["name"], n["file_key_name"].split(".")[-1], n["column_name"])
    for u, n in manifiesto["nodes"].items()
    if n["resource_type"] == "test" and n.get("test_metadata") and u in bien
}


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


def valor(consulta):
    try:
        return con.execute(consulta).fetchone()[0]
    except duckdb.Error:
        return None


def padres(modelo):
    return " ".join(manifiesto["parent_map"].get(f"model.biblioteca.{modelo}", []))


def columnas(tabla):
    try:
        return set(con.execute(f"SELECT * FROM {tabla} LIMIT 0").df().columns)
    except duckdb.Error:
        return set()


comprobar(1, columnas("dim_socio") == {"socio_id", "ciudad", "tipo"} and columnas("dim_libro") == {"libro_id", "titulo", "genero"}
          and {"fecha", "mes"} <= columnas("dim_fecha"))
comprobar(2, columnas("fct_prestamos") == {"prestamo_id", "socio_id", "libro_id", "fecha", "dias", "dias_atraso", "multa_usd"}
          and valor("SELECT count(*) FROM fct_prestamos") == 300)
claves = {("dim_socio", "socio_id"), ("dim_libro", "libro_id"), ("dim_fecha", "fecha"), ("fct_prestamos", "prestamo_id")}
comprobar(3, all({("unique", m, c), ("not_null", m, c)} <= pruebas for m, c in claves))
comprobar(4, {("relationships", "fct_prestamos", c) for c in ("socio_id", "libro_id", "fecha")} <= pruebas)
resultado = con.execute(open("consulta.sql").read()).df()
comprobar(5, set(resultado.columns) == {"genero", "tipo", "prestamos", "multa"} and resultado["prestamos"].sum() == 300)
