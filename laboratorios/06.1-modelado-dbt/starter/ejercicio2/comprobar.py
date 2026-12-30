"""Comprobacion del ejercicio 2. Correla despues de dbt build:

    python3 comprobar.py

No la modifiques.
"""

import json

import duckdb

con = duckdb.connect("clinica.duckdb", read_only=True)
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
    return " ".join(manifiesto["parent_map"].get(f"model.clinica.{modelo}", []))


comprobar(1, "raw.citas" in padres("stg_citas") and "raw.pagos" in padres("stg_pagos")
          and valor("SELECT typeof(fecha) FROM stg_citas LIMIT 1") == "DATE")
comprobar(2, valor("SELECT count(*) FROM int_citas") == valor("SELECT count(DISTINCT id) FROM raw.citas")
          == valor("SELECT count(DISTINCT cita_id) FROM int_citas"))
comprobar(3, valor("SELECT count(*) FROM int_citas_con_pago") == valor("SELECT count(DISTINCT id) FROM raw.citas")
          and abs((valor("SELECT sum(total_pagado) FROM int_citas_con_pago") or 0) - valor("SELECT sum(valor) FROM raw.pagos")) < 0.01)
nombres = {(tipo, columna) for tipo, modelo, columna in pruebas if modelo == "int_citas_con_pago"}
comprobar(4, {("unique", "cita_id"), ("not_null", "cita_id"), ("accepted_values", "estado"), ("relationships", "paciente_id")} <= nombres)
propia = manifiesto["nodes"].get("test.clinica.total_pagado_coincide", {})
comprobar(5, len(propia.get("depends_on", {}).get("nodes", [])) == 2 and "test.clinica.total_pagado_coincide" in bien)
