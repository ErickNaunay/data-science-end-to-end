import numpy as np
import pytest
from fastapi.testclient import TestClient

from servicio import api

PAR = {"publication_year": 2024, "award_start_year": 2020, "authors_count": 3,
       "work_field_name": "Salud", "award_field_name": "Salud"}


class ModeloPrueba:
    classes_ = [0, 1]

    def predict_proba(self, x):
        assert x.iloc[0]["afinidad_campo"] == "igual"
        assert x.iloc[0]["antiguedad"] == 4
        return np.array([[0.75, 0.25]])


@pytest.fixture
def cliente(monkeypatch):
    monkeypatch.setattr(api, "modelo", ModeloPrueba())
    return TestClient(api.app)


def test_salud(cliente):
    assert cliente.get("/salud").json()["modelo_cargado"] is True


def test_prediccion(cliente):
    r = cliente.post("/predecir", json=PAR)
    assert r.status_code == 200
    assert r.json()["probabilidad_vinculo"] == 0.25


def test_peticion_invalida(cliente):
    assert cliente.post("/predecir", json={"publication_year": 2024}).status_code == 422
