"""Features de los viajes. La usan el entrenamiento y el servicio."""

import numpy as np
import pandas as pd

MANHATTAN = ["Midtown", "Upper East Side", "Upper West Side", "Lower Manhattan", "Harlem"]


def agregar_features(viajes):
    """Devuelve una copia con las features. Solo usa columnas que existen al
    pedir el taxi, y cada fila se calcula sin mirar las demas."""
    viajes = viajes.copy()
    inicio = pd.to_datetime(viajes["fecha_hora_inicio"])
    hora = inicio.dt.hour
    viajes["hora_sin"] = np.sin(2 * np.pi * hora / 24)
    viajes["hora_cos"] = np.cos(2 * np.pi * hora / 24)
    viajes["es_hora_pico"] = (hora.isin([7, 8, 9, 16, 17, 18, 19]) & (inicio.dt.dayofweek < 5)).astype(int)
    desde_jfk = (viajes["zona_origen"] == "JFK Airport") & viajes["zona_destino"].isin(MANHATTAN)
    hacia_jfk = viajes["zona_origen"].isin(MANHATTAN) & (viajes["zona_destino"] == "JFK Airport")
    viajes["es_tarifa_fija"] = (desde_jfk | hacia_jfk).astype(int)
    return viajes
