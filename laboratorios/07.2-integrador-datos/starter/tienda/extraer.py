"""Guarda en el lake las ventas de una fecha, como llegaron.

    python3 extraer.py 2026-05-01
"""

import json
import sys
from pathlib import Path

from fuente import consultar

fecha = sys.argv[1]
ventas = consultar(fecha)
carpeta = Path(f"lago/ventas/fecha={fecha}")
carpeta.mkdir(parents=True, exist_ok=True)
(carpeta / "datos.json").write_text("\n".join(json.dumps(v) for v in ventas))
print(f"{len(ventas)} envios guardados en {carpeta}")
