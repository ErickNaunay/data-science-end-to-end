"""Comprobacion de los ejercicios 2 y 3. Correla despues de pipeline.py:

    python3 comprobar.py 2
    python3 comprobar.py 3

No la modifiques.
"""

import json
import sys
from pathlib import Path

import duckdb

# Sin base todavia, las consultas fallan y los pasos dicen revisa.
con = duckdb.connect("bicicletas.duckdb", read_only=True) if Path("bicicletas.duckdb").exists() else duckdb.connect()


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


def valor(consulta):
    try:
        return con.execute(consulta).fetchone()[0]
    except duckdb.Error:
        return None


dias = len(list(Path("lago/viajes").glob("fecha=*"))) if Path("lago/viajes").exists() else 0
if sys.argv[1:] == ["2"]:
    comprobar(1, dias >= 3 and all("envio_id" in json.loads(a.read_text().splitlines()[0]) for a in Path("lago/viajes").glob("*/datos.json")))
    comprobar(2, valor("SELECT count(*) = count(DISTINCT envio_id) FROM raw.viajes"))
    comprobar(3, valor("SELECT typeof(inicio) FROM stg_viajes LIMIT 1") == "TIMESTAMP")
    comprobar(4, valor("SELECT count(*) FROM int_viajes") == 80 * dias == valor("SELECT count(DISTINCT viaje_id) FROM int_viajes"))
    archivo = Path("dbt/target/run_results.json")
    resultados = json.loads(archivo.read_text())["results"] if archivo.exists() else []
    pruebas = [r["status"] for r in resultados if r["unique_id"].startswith("test.")]
    comprobar(5, valor("SELECT count(*) FROM dim_estacion") == 9 and len(pruebas) >= 5 and set(pruebas) == {"pass"})
else:
    malo = "SELECT count(*) FROM raw.viajes WHERE fecha = '2026-05-04' AND duracion < 60"
    # Solo cuenta el codigo despues del TODO 6, no los comentarios.
    codigo = [linea for linea in Path("cargar.py").read_text().split("TODO 6")[1].splitlines() if not linea.strip().startswith("#")]
    comprobar(6, any("sys.exit(" in linea for linea in codigo) and valor(malo) == 0)
    obt = "read_parquet('salida/obt/*/*.parquet', hive_partitioning = true)"
    comprobar(7, valor(f"SELECT count(*) = count(DISTINCT viaje_id) FROM {obt}") and valor(f"SELECT count(barrio_destino) FROM {obt}") == valor("SELECT count(*) FROM fct_viajes"))
    comprobar(8, valor("SELECT count(DISTINCT fecha) FROM fct_viajes WHERE fecha BETWEEN '2026-05-01' AND '2026-05-06'") == 6)
    comprobar(9, (valor("SELECT avg(duracion_min) FROM fct_viajes WHERE fecha = '2026-05-04'") or 0) > 5 and valor("SELECT count(*) FROM fct_viajes") == 80 * dias)
