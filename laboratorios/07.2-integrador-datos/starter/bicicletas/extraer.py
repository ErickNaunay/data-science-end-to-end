"""Guarda en el lake los viajes de una fecha, como llegaron.

    python3 extraer.py 2026-05-01
"""

import json
import sys
from pathlib import Path

from fuente import consultar

fecha = sys.argv[1]
version = int(sys.argv[2]) if len(sys.argv) > 2 else 1

# TODO 1: guarda los viajes de la fecha en lago/viajes/fecha=<fecha>/datos.json,
# un JSON por linea y sin transformar.
sys.exit("Falta el TODO 1")
