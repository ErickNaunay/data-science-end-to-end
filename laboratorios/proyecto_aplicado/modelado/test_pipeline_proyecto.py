import numpy as np
import pandas as pd
import pytest
from pipeline_proyecto import agregar_features, construir_preparacion, cargar_y_dividir
import pipeline_proyecto


@pytest.fixture
def pares():
    return pd.DataFrame({
        "work_key": np.repeat(np.arange(10), 2), "label": [1, 0] * 10,
        "publication_year": [2023] * 20, "award_start_year": [2020, np.nan] * 10,
        "authors_count": [2, 4] * 10, "work_field_name": ["Salud"] * 20,
        "award_field_name": ["Salud", None] * 10,
    })


def test_features_conocidas_y_ausentes(pares):
    datos = agregar_features(pares)
    assert datos.afinidad_campo.iloc[:2].tolist() == ["igual", "desconocido"]
    assert datos.antiguedad.iloc[0] == 3 and pd.isna(datos.antiguedad.iloc[1])


def test_separacion_por_publicacion(pares, monkeypatch):
    monkeypatch.setattr(pipeline_proyecto, "cargar_desarrollo", lambda: (pares, {}))
    ent, val, _, _ = cargar_y_dividir()
    assert set(pares.loc[ent.index, "work_key"]).isdisjoint(pares.loc[val.index, "work_key"])
    assert set(ent.columns) == {"afinidad_campo", "antiguedad", "authors_count"}


def test_categoria_nueva_y_numero_ausente(pares):
    iniciales = agregar_features(pares.iloc[[0, 2]])
    preparacion = construir_preparacion().fit(iniciales)
    nuevo = agregar_features(pares.iloc[[1]].assign(award_field_name="Física"))
    salida = preparacion.transform(nuevo)
    assert np.isfinite(salida).all()
    assert salida.shape == (1, len(preparacion.get_feature_names_out()))
