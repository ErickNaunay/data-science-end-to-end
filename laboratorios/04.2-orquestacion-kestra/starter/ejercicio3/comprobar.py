"""Comprobacion del ejercicio 3. Lee el flow en Kestra y la tabla inventario.

    python3 comprobar.py

Correla desde esta carpeta. No la modifiques.
"""

import datetime
import json
import subprocess

import requests

KESTRA = "http://localhost:8080/api/v1/main"
USUARIO = ("admin@kestra.io", "Admin1234")
CONSULTA = "SELECT fecha, count(*), count(DISTINCT articulo) FROM inventario GROUP BY fecha"


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


respuesta = requests.get(f"{KESTRA}/flows/curso.inventario/inventario_semanal", auth=USUARIO)
flow = respuesta.json() if respuesta.status_code == 200 else {}
comandos = ((flow.get("tasks") or [{}])[0]).get("commands") or []
if isinstance(comandos, str):
    comandos = json.loads(comandos)
disparadores = flow.get("triggers") or [{}]

salida = subprocess.run(
    ["docker", "compose", "-f", "../docker-compose.yml", "exec", "-T", "almacen",
     "sh", "-c", f'PGPASSWORD=$POSTGRES_PASSWORD psql -h localhost -U almacen -d almacen -tAc "{CONSULTA}"'],
    capture_output=True, text=True,
).stdout
filas = [linea.split("|") for linea in salida.split() if linea.count("|") == 2]
hoy = datetime.date.today()
lunes = [f for f in filas if datetime.date.fromisoformat(f[0]).weekday() == 0 and datetime.date.fromisoformat(f[0]) < hoy]

comprobar(1, bool(filas) and all(total == distintos for _, total, distintos in filas))
comprobar(2, any("trigger.date" in c for c in comandos))
comprobar(3, disparadores[0].get("cron") == "0 7 * * 1")
comprobar(4, len(lunes) >= 3)

respuesta = requests.get(
    f"{KESTRA}/executions/search",
    params={"filters[namespace][EQUALS]": "curso.inventario", "filters[flowId][EQUALS]": "inventario_semanal", "size": 100},
    auth=USUARIO,
)
ejecuciones = respuesta.json().get("results", []) if respuesta.status_code == 200 else []


def es_replay_de_un_lunes(ejecucion):
    """Kestra marca la ejecucion que crea un Replay con la etiqueta system.replay."""
    etiquetas = {e.get("key"): e.get("value") for e in ejecucion.get("labels") or []}
    fecha = ((ejecucion.get("trigger") or {}).get("variables") or {}).get("date") or ""
    return (
        etiquetas.get("system.replay") == "true"
        and ejecucion["state"]["current"] == "SUCCESS"
        and fecha[:10] in {f for f, _, _ in lunes}
    )


comprobar(5, any(es_replay_de_un_lunes(e) for e in ejecuciones) and all(total == distintos for _, total, distintos in filas))
