"""Registra las lecturas de una estacion de clima. No la modifiques.

    python ingesta_clima.py acceso
    python ingesta_clima.py registrar
    python ingesta_clima.py resumen
"""

import random
import sys

paso = sys.argv[1]

if paso == "acceso":
    print("Credencial de la estacion aceptada")
elif paso == "registrar":
    if random.random() < 0.6:
        sys.exit("429: demasiadas consultas por minuto. Espera antes de repetir.")
    print("24 lecturas registradas")
elif paso == "resumen":
    print("Temperatura promedio: 14.6 grados")
