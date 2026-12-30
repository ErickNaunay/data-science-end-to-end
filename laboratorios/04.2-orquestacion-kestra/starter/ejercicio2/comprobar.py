"""Comprobacion del ejercicio 2. Lee el flow y sus ejecuciones en Kestra.

    python3 comprobar.py

No la modifiques.
"""

import requests

KESTRA = "http://localhost:8080/api/v1/main"
USUARIO = ("admin@kestra.io", "Admin1234")


def comprobar(numero, condicion):
    print(f"Paso {numero}: {'OK' if condicion else 'revisa'}")


respuesta = requests.get(f"{KESTRA}/flows/curso.clima/lecturas_clima", auth=USUARIO)
flow = respuesta.json() if respuesta.status_code == 200 else {}
tareas = flow.get("tasks") or []
nombres = [t["id"] for t in tareas]
por_id = {t["id"]: t for t in tareas}
retry = por_id.get("registrar", {}).get("retry") or {}

comprobar(1, bool(flow))
comprobar(2, nombres[:1] == ["comprobar_acceso"] and not por_id["comprobar_acceso"].get("retry"))
comprobar(3, retry.get("type") == "exponential" and retry.get("maxAttempts") == 6 and retry.get("interval") == "PT2S")
comprobar(4, nombres == ["comprobar_acceso", "registrar", "resumen"])

respuesta = requests.get(
    f"{KESTRA}/executions/search",
    params={"filters[namespace][EQUALS]": "curso.clima", "filters[flowId][EQUALS]": "lecturas_clima", "size": 100},
    auth=USUARIO,
)
ejecuciones = respuesta.json().get("results", []) if respuesta.status_code == 200 else []
comprobar(5, sum(e["state"]["current"] in ("SUCCESS", "WARNING") for e in ejecuciones) >= 3)
