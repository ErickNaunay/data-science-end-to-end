"""Pruebas de costo_envios.py.

    pytest -v
"""

import pandas as pd
import pytest

from costo_envios import entrenar, estimar_lote


@pytest.fixture(scope="session")
def modelo():
    return entrenar()


def envios(*cambios):
    base = {"peso_kg": 5.0, "distancia_km": 100, "tipo": "normal"}
    return pd.DataFrame([{"id_envio": i + 1, **base, **cambio} for i, cambio in enumerate(cambios)])


def test_una_fila_por_envio_en_el_mismo_orden(modelo):
    salida = estimar_lote(modelo, envios({"peso_kg": 9.0}, {"peso_kg": 1.0}, {}), "v7")
    # TODO 1: comprueba que los id_envio son 1, 2 y 3, en ese orden.


def test_linaje(modelo):
    salida = estimar_lote(modelo, envios({}, {}), "v7")
    # TODO 2: comprueba que todas las filas llevan la version que se paso.


def test_el_peso_sube_el_costo(modelo):
    salida = estimar_lote(modelo, envios({"peso_kg": 2.0}, {"peso_kg": 20.0}), "v7")
    # TODO 3: comprueba que el envio de 20 kg cuesta al menos 5 dolares mas que el
    # de 2 kg.


def test_el_refrigerado_cuesta_mas(modelo):
    salida = estimar_lote(modelo, envios({}, {"tipo": "refrigerado"}), "v7")
    # TODO 4: comprueba que el refrigerado cuesta al menos 3 dolares mas que el normal.
