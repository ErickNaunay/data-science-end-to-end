import json

import numpy as np
import pytest
from fastapi.testclient import TestClient

from monitoreo.deriva import MonitorDeDeriva
from servicio import api

PAR = {"publication_year": 2024, "award_start_year": 2020, "authors_count": 3,
       "work_field_name": "Salud", "award_field_name": "Salud"}
REFERENCIA_PRUEBA = {
    "antiguedad": {"cortes": [2.0, 5.0], "proporciones": [0.3, 0.4, 0.3]},
    "afinidad_campo": {"categorias": ["igual", "distinto", "desconocido"], "proporciones": [0.5, 0.5, 0.0]},
}


class ModeloPrueba:
    classes_ = [0, 1]

    def predict_proba(self, x):
        assert x.iloc[0]["afinidad_campo"] == "igual"
        assert x.iloc[0]["antiguedad"] == 4
        return np.array([[0.75, 0.25]])


@pytest.fixture
def cliente(monkeypatch, tmp_path):
    monkeypatch.setattr(api, "modelo", ModeloPrueba())
    monkeypatch.setattr(api, "version_modelo", "7")
    monkeypatch.setattr(api, "RUTA_REGISTRO", tmp_path / "predicciones.jsonl")
    monkeypatch.setattr(api, "metricas", api.Metricas())
    monkeypatch.setattr(api, "monitor_deriva", MonitorDeDeriva(REFERENCIA_PRUEBA, ventana=4, umbral=0.15))
    return TestClient(api.app)


def test_salud(cliente):
    r = cliente.get("/salud").json()
    assert r["modelo_cargado"] is True
    assert r["version_modelo"] == "7"


def test_prediccion(cliente):
    r = cliente.post("/predecir", json=PAR)
    assert r.status_code == 200
    datos = r.json()
    assert datos["probabilidad_vinculo"] == 0.25
    assert datos["version_modelo"] == "7"
    assert datos["id_prediccion"]


def test_peticion_invalida(cliente):
    assert cliente.post("/predecir", json={"publication_year": 2024}).status_code == 422


def test_registro_de_predicciones(cliente):
    r = cliente.post("/predecir", json=PAR).json()
    lineas = [json.loads(linea) for linea in api.RUTA_REGISTRO.read_text(encoding="utf-8").splitlines()]
    assert len(lineas) == 1
    assert lineas[0]["id_prediccion"] == r["id_prediccion"]
    assert lineas[0]["version_modelo"] == "7"
    assert lineas[0]["probabilidad_vinculo"] == 0.25
    assert lineas[0]["work_field_name"] == "Salud"


def test_metricas_separa_validacion_y_servidor(cliente, monkeypatch):
    assert cliente.post("/predecir", json=PAR).status_code == 200
    assert cliente.post("/predecir", json={"publication_year": 2024}).status_code == 422
    monkeypatch.setattr(api, "modelo", None)
    assert cliente.post("/predecir", json=PAR).status_code == 503
    resumen = cliente.get("/metricas").json()
    assert resumen["peticiones"] == 3
    assert resumen["errores_validacion"] == 1
    assert resumen["errores_servidor"] == 1
    assert resumen["latencia_p50_ms"] >= 0
    assert resumen["latencia_p95_ms"] >= resumen["latencia_p50_ms"]


def test_deriva_alerta_en_ventana_sesgada(cliente):
    assert cliente.get("/deriva").json() == {"pares_en_ventana": 0, "psi": {}, "alerta": False}
    for _ in range(4):
        assert cliente.post("/predecir", json=PAR).status_code == 200
    estado = cliente.get("/deriva").json()
    assert estado["pares_en_ventana"] == 4
    assert estado["psi"]["afinidad_campo"] > 0.15
    assert estado["alerta"] is True
