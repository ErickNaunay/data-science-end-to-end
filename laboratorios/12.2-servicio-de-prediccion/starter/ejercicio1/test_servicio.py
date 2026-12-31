"""Pruebas del servicio.

    pytest -v

TestClient manda peticiones sin levantar un servidor. Las pruebas usan un modelo
pequeno que siempre responde 20: revisan el contrato y no la calidad del modelo.
"""

import json

import pandas as pd
import pytest
from fastapi.testclient import TestClient
from sklearn.dummy import DummyRegressor
from sklearn.pipeline import Pipeline

import servicio
from features_taxis import agregar_features
from preparacion_taxis import CATEGORICAS, NUMERICAS, YA_LISTAS, preparacion

VIAJE = {
    "fecha_hora_inicio": "2026-11-05 08:30", "zona_origen": "Midtown", "zona_destino": "Harlem",
    "distancia_km": 10.0, "pasajeros": 2, "metodo_pago": "tarjeta",
}


@pytest.fixture
def cliente(monkeypatch, tmp_path):
    viajes = agregar_features(pd.DataFrame([VIAJE, VIAJE]))
    modelo = Pipeline([("preparar", preparacion()), ("modelo", DummyRegressor())])
    monkeypatch.setattr(servicio, "modelo", modelo.fit(viajes[NUMERICAS + YA_LISTAS + CATEGORICAS], [20.0, 20.0]))
    monkeypatch.setattr(servicio, "RUTA_REGISTRO", str(tmp_path / "predicciones.jsonl"))
    return TestClient(servicio.app)


def test_un_viaje_valido_recibe_tarifa(cliente):
    respuesta = cliente.post("/predecir", json=VIAJE)
    assert respuesta.status_code == 200
    assert respuesta.json()["tarifa_estimada"] == 20.0


def test_sin_zona_de_origen_responde_422(cliente):
    incompleto = {clave: valor for clave, valor in VIAJE.items() if clave != "zona_origen"}
    assert cliente.post("/predecir", json=incompleto).status_code == 422


def test_distancia_negativa_responde_422(cliente):
    assert cliente.post("/predecir", json={**VIAJE, "distancia_km": -3}).status_code == 422


def test_metodo_de_pago_desconocido_responde_422(cliente):
    assert cliente.post("/predecir", json={**VIAJE, "metodo_pago": "cheque"}).status_code == 422


def test_sin_modelo_responde_con_la_formula(cliente, monkeypatch):
    monkeypatch.setattr(servicio, "modelo", None)
    respuesta = cliente.post("/predecir", json=VIAJE).json()
    assert respuesta["origen"] == "respaldo"
    assert respuesta["tarifa_estimada"] == 29.0


def test_cada_prediccion_queda_registrada(cliente):
    enviada = cliente.post("/predecir", json=VIAJE).json()
    with open(servicio.RUTA_REGISTRO) as archivo:
        linea = json.loads(archivo.readline())
    assert linea["id_prediccion"] == enviada["id_prediccion"]
    assert linea["entrada"]["zona_origen"] == "Midtown"
