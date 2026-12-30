"""Corre la cadena completa para una o varias fechas.

    python3 pipeline.py 2026-05-01 2026-05-02 2026-05-03
    python3 pipeline.py --version 2 2026-05-04

Hace en tu terminal lo que hace un flow de Kestra: respeta el orden, reintenta
lo que puede arreglarse solo y se detiene si una etapa falla.
"""

import subprocess
import sys
import time


def etapa(nombre, comando, intentos=1, carpeta="."):
    """Corre un comando. Entre intentos espera 1, 2, 4... segundos."""
    for intento in range(1, intentos + 1):
        resultado = subprocess.run(comando, cwd=carpeta, capture_output=True, text=True)
        if resultado.returncode == 0:
            print(f"[{nombre}] {(resultado.stdout.strip().splitlines() or ['listo'])[-1]}")
            return
        print(f"[{nombre}] fallo el intento {intento} de {intentos}")
        if intento < intentos:
            time.sleep(2 ** (intento - 1))
    print("\n".join((resultado.stdout + resultado.stderr).strip().splitlines()[-6:]))
    sys.exit(f"La cadena se detuvo en: {nombre}")


argumentos = sys.argv[1:]
version = "1"
if argumentos[:1] == ["--version"]:
    version, argumentos = argumentos[1], argumentos[2:]

for fecha in argumentos:
    # Solo la extraccion se reintenta: es la unica que falla por la red.
    etapa(f"extraer {fecha}", [sys.executable, "extraer.py", fecha, version], intentos=5)
    etapa(f"cargar {fecha}", [sys.executable, "cargar.py", fecha])
etapa("dbt", ["dbt", "build"], carpeta="dbt")
etapa("obt", [sys.executable, "obt.py"])
