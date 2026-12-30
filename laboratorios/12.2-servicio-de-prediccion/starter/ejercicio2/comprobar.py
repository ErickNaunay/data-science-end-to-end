"""python comprobar.py     imprime OK o revisa por cada paso. No lo modifiques."""

import subprocess
import sys

from fastapi.testclient import TestClient

import servicio_fraude

if servicio_fraude.modelo is None:
    raise SystemExit("Corre primero python entrenar_fraude.py")

RIESGOSO = {"fecha_hora": "2026-11-04 02:40", "metodo": "app", "monto": 41.30, "distancia_km": 8.6, "tarjeta_nueva": 1, "intentos_fallidos": 2, "viajes_previos": 0}
TRANQUILO = {"fecha_hora": "2026-11-04 14:10", "metodo": "tarjeta", "monto": 19.80, "distancia_km": 6.3, "tarjeta_nueva": 0, "intentos_fallidos": 0, "viajes_previos": 22}
cliente = TestClient(servicio_fraude.app, raise_server_exceptions=False)


def codigo(**cambios):
    return cliente.post("/evaluar_pago", json={**RIESGOSO, **cambios}).status_code


def respuesta(pago):
    r = cliente.post("/evaluar_pago", json=pago)
    return r.json() if r.status_code == 200 else {}


def pruebas():
    orden = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "test_servicio_fraude.py"]
    r = subprocess.run(orden, capture_output=True, text=True)
    fuente = open("test_servicio_fraude.py").read()
    return r.returncode == 0 and "2 passed" in r.stdout and fuente.count("assert ") >= 3


faltantes = [cliente.post("/evaluar_pago", json={k: v for k, v in RIESGOSO.items() if k != campo}).status_code for campo in RIESGOSO]
riesgoso, tranquilo = respuesta(RIESGOSO), respuesta(TRANQUILO)
pasos = [
    set(faltantes) == {422},
    codigo() == 200 and codigo(monto=-1) == codigo(distancia_km=0) == codigo(metodo="cheque") == codigo(viajes_previos=-2) == 422,
    riesgoso.get("probabilidad_fraude", 0) > 0.5 > tranquilo.get("probabilidad_fraude", 1),
    riesgoso.get("revisar") is True and tranquilo.get("revisar") is False,
    pruebas(),
]
for numero, correcto in enumerate(pasos, start=1):
    print(f"Paso {numero}: {'OK' if correcto else 'revisa'}")
