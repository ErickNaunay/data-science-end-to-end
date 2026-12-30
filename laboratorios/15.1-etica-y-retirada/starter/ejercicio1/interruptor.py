"""Interruptor del modelo de tarifas.

El servicio lee estado.json en cada peticion. Para apagar el modelo se cambia ese
archivo: no hay que tocar el codigo ni volver a desplegar.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ESTADO = Path("estado.json")
DISTANCIA_MEDIANA = 6.93


def cambiar(activo, motivo, responsable):
    """Deja escrito quien lo cambio, cuando y por que."""
    ESTADO.write_text(json.dumps({"modelo_activo": activo, "motivo": motivo, "responsable": responsable, "fecha": datetime.now(timezone.utc).isoformat()}, indent=2))


def formula(distancia_km, ajuste=1.0):
    distancia = DISTANCIA_MEDIANA if distancia_km != distancia_km else distancia_km
    return round(ajuste * (5 + 2.4 * distancia), 2)


def tarifa(estimada_por_el_modelo, distancia_km, ajuste=1.0):
    """Devuelve la tarifa y de donde salio."""
    estado = json.loads(ESTADO.read_text()) if ESTADO.exists() else {"modelo_activo": True}
    # TODO 4: si el modelo esta apagado, responde con formula(distancia_km, ajuste) y
    # origen "respaldo".
    return estimada_por_el_modelo, "modelo"
