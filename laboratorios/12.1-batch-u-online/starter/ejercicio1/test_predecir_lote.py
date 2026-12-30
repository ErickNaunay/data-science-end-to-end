"""Pruebas del proceso por lotes.

    pytest -v

Hay tres tipos: de codigo (forma de la salida), de linaje y de comportamiento.
Cada prueba arma sus propios viajes. El modelo se entrena aqui con los datos de
la carpeta, asi corren igual en tu maquina y en GitHub Actions.
"""

import pandas as pd
import pytest
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.pipeline import Pipeline

from predecir_lote import COLUMNAS, guardar, predecir_lote
from preparacion_taxis import OBJETIVO, preparacion

VIAJE = {
    "id_viaje": 1, "zona_origen": "Midtown", "zona_destino": "Harlem", "distancia_km": 6.0, "pasajeros": 1.0,
    "metodo_pago": "tarjeta", "hora_sin": 0.5, "hora_cos": 0.866, "es_fin_de_semana": 0, "es_hora_pico": 0, "es_tarifa_fija": 0,
}


def viajes(*cambios):
    """viajes({"distancia_km": 2}, {}) arma dos viajes: uno con ese cambio y otro igual a VIAJE."""
    return pd.DataFrame([{**VIAJE, "id_viaje": i + 1, **cambio} for i, cambio in enumerate(cambios)])


@pytest.fixture(scope="session")
def modelo():
    datos = pd.read_csv("viajes_features.csv")
    return Pipeline([("preparar", preparacion()), ("modelo", GradientBoostingRegressor(random_state=42))]).fit(datos[COLUMNAS], datos[OBJETIVO])


def estimar(modelo, *cambios):
    return predecir_lote(modelo, viajes(*cambios), "v1", "2026-11-05")


# Codigo
def test_una_fila_por_viaje_en_el_mismo_orden(modelo):
    assert estimar(modelo, {}, {}, {})["id_viaje"].tolist() == [1, 2, 3]


def test_un_viaje_incompleto_tambien_se_estima(modelo):
    assert estimar(modelo, {"pasajeros": None})["tarifa_estimada"].notna().all()


# Linaje
def test_cada_fila_dice_que_modelo_la_produjo(modelo):
    salida = estimar(modelo, {}, {})
    assert (salida["version_modelo"] == "v1").all()
    assert (salida["fecha_lote"] == "2026-11-05").all()


def test_repetir_el_lote_no_duplica(modelo, tmp_path):
    ruta = tmp_path / "tarifas.csv"
    guardar(estimar(modelo, {}, {}), ruta, "2026-11-05")
    assert guardar(estimar(modelo, {}, {}), ruta, "2026-11-05") == 2


# Comportamiento
def test_un_viaje_largo_cuesta_mas_que_uno_corto(modelo):
    corto, largo = estimar(modelo, {"distancia_km": 2.0}, {"distancia_km": 12.0})["tarifa_estimada"]
    # TODO 4: el viaje largo tiene 10 km mas. Comprueba que cuesta al menos 10
    # dolares mas.
    assert corto > 0


def test_la_tarifa_fija_del_aeropuerto(modelo):
    a_jfk = {"zona_destino": "JFK Airport", "distancia_km": 26.0, "es_tarifa_fija": 1}
    # TODO 5: la tarifa de Manhattan a JFK es 70. Comprueba que la estimada queda
    # entre 65 y 75.
    assert len(estimar(modelo, a_jfk)) == 1
