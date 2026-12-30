"""Pruebas del servicio de fraude.

    pytest -v
"""

from fastapi.testclient import TestClient

import servicio_fraude

PAGO = {
    "fecha_hora": "2026-11-04 02:40", "metodo": "app", "monto": 41.30, "distancia_km": 8.6,
    "tarjeta_nueva": 1, "intentos_fallidos": 2, "viajes_previos": 0,
}
cliente = TestClient(servicio_fraude.app)


# TODO 5: escribe dos pruebas. test_pago_valido: el codigo es 200 y la respuesta
# tiene probabilidad_fraude y revisar. test_pago_invalido: un pago sin monto y otro
# con monto negativo responden 422.
