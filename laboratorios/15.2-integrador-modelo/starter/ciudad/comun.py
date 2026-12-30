"""Lo que comparten todos los pasos del hotel de ciudad: columnas, costos y lectura."""

import duckdb
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

HOTEL = "City Hotel"
RUTA_DB = "ciudad.duckdb"
MODELO = "cancelaciones-ciudad"

# country se guarda para medir el error por grupo y no entra al modelo.
NUMERICAS = [
    "lead_time", "noches", "mes", "adults", "children", "adr", "previous_cancellations",
    "previous_bookings_not_canceled", "days_in_waiting_list", "total_of_special_requests",
]
# TODO 1: una de estas columnas se conoce cuando el huesped ya llego o ya cancelo.
# Quitala.
CATEGORICAS = [
    "meal", "market_segment", "distribution_channel", "reserved_room_type", "deposit_type",
    "customer_type", "agent",
    "reservation_status",
]

COSTO_REUBICAR = 200   # se vendio dos veces la habitacion y el huesped llego
COSTO_VACIA = 100      # cancelo y la habitacion quedo vacia
UMBRALES = [round(u, 2) for u in np.arange(0.30, 0.96, 0.05)]


def leer(periodo):
    """periodo: "entrenamiento", "validacion" o "produccion"."""
    with duckdb.connect(RUTA_DB, read_only=True) as con:
        return con.execute("SELECT * FROM reservas_modelo WHERE periodo = ? ORDER BY arrival_date, id_reserva", [periodo]).df()


def preparacion(columnas_num=NUMERICAS, columnas_cat=CATEGORICAS):
    numericas = Pipeline([("imputar", SimpleImputer(strategy="median")), ("escalar", StandardScaler())])
    categoricas = OneHotEncoder(handle_unknown="ignore", min_frequency=30, sparse_output=False)
    return ColumnTransformer([("num", numericas, columnas_num), ("cat", categoricas, columnas_cat)])


def costo(cancelo, probabilidad, umbral):
    """Euros que cuesta cada reserva si se revende toda habitacion con probabilidad >= umbral."""
    cancelo, revender = np.asarray(cancelo) == 1, np.asarray(probabilidad) >= umbral
    return np.where(~cancelo & revender, COSTO_REUBICAR, np.where(cancelo & ~revender, COSTO_VACIA, 0))
