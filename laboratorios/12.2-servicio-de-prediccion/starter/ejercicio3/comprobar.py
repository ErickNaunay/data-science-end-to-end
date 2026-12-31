"""python comprobar.py     imprime OK o revisa por cada paso. No lo modifiques.

El paso 5 usa el contenedor si ya lo levantaste en el puerto 8000:

    docker build -t servicio-alquiler .
    docker run --rm -d -p 8000:8000 --name alquiler servicio-alquiler
    python comprobar.py
    docker stop alquiler     (si el contenedor sigue corriendo)
"""

import json
import os
import subprocess
import sys
import tempfile
import urllib.request

if not os.path.exists("modelo_alquiler.joblib"):
    raise SystemExit("Corre primero python entrenar_alquiler.py")

DEPARTAMENTO = {"barrio": "La Floresta", "area_m2": 70, "habitaciones": 2, "antiguedad": 10, "amoblado": 0}
CODIGO = """
import json
from fastapi.testclient import TestClient
import servicio_alquiler as s
c = TestClient(s.app)
print(json.dumps([c.get("/salud").json(), c.post("/estimar", json=%r).json()]))
""" % DEPARTAMENTO


def correr(ruta_modelo):
    with tempfile.TemporaryDirectory() as carpeta:
        registro = os.path.join(carpeta, "registro.jsonl")
        r = subprocess.run([sys.executable, "-c", CODIGO], capture_output=True, text=True, env={**os.environ, "RUTA_MODELO": ruta_modelo, "RUTA_REGISTRO": registro})
        lineas = [json.loads(linea) for linea in open(registro)] if os.path.exists(registro) else []
        salud, estimado = json.loads(r.stdout.strip().split("\n")[-1]) if r.returncode == 0 else ({}, {})
        return r.returncode == 0, salud, estimado, lineas


def arranca_sin_modelo():
    orden = [sys.executable, "-c", "import servicio_alquiler"]
    return subprocess.run(orden, capture_output=True, env={**os.environ, "RUTA_MODELO": "no_existe.joblib"}).returncode == 0


def contenedor():
    datos = json.dumps(DEPARTAMENTO).encode()
    peticion = urllib.request.Request("http://localhost:8000/estimar", datos, {"Content-Type": "application/json"})
    try:
        return json.load(urllib.request.urlopen(peticion, timeout=5))["origen"] == "modelo"
    except Exception:
        return False


con, sin = correr("modelo_alquiler.joblib"), correr("no_existe.joblib")
pasos = [
    con[0] and arranca_sin_modelo(),
    con[1].get("estado") == "ok" and sin[1].get("estado") == "respaldo",
    con[2].get("origen") == "modelo" and sin[2].get("origen") == "respaldo" and sin[2].get("alquiler_estimado") == 490,
    len(con[3]) == 1 and con[3][0].get("id_prediccion") == con[2].get("id_prediccion") and con[3][0].get("entrada") == DEPARTAMENTO,
    contenedor(),
]
for numero, correcto in enumerate(pasos, start=1):
    print(f"Paso {numero}: {'OK' if correcto else 'revisa'}")
