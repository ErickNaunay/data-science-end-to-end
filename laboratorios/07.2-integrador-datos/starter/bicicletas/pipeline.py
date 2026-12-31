"""Corre la cadena completa para una o varias fechas.

    python3 pipeline.py 2026-05-01 2026-05-02 2026-05-03
    python3 pipeline.py --version 2 2026-05-04

Hace en tu terminal lo que hace un flow de Kestra: respeta el orden, reintenta
lo que puede arreglarse solo y se detiene si una etapa falla.
"""

import subprocess
import sys
import time


def lineas_del_error(salida):
    """Las pruebas de dbt que fallaron y el resumen. Si no hay, las ultimas 6 lineas."""
    lineas = salida.strip().splitlines()
    pruebas = [linea for linea in lineas if " FAIL " in linea or "Done." in linea]
    return pruebas or lineas[-6:]


def etapa(nombre, comando, intentos=1, carpeta="."):
    """Corre un comando. Solo reintenta si fallo la red (ConnectionError). Entre
    intentos espera 1, 2, 4... segundos."""
    for intento in range(1, intentos + 1):
        resultado = subprocess.run(comando, cwd=carpeta, capture_output=True, text=True)
        if resultado.returncode == 0:
            print(f"[{nombre}] {(resultado.stdout.strip().splitlines() or ['listo'])[-1]}")
            return
        print(f"[{nombre}] fallo el intento {intento} de {intentos}")
        # Un error del codigo falla igual en el siguiente intento.
        if "ConnectionError" not in resultado.stderr:
            break
        if intento < intentos:
            time.sleep(2 ** (intento - 1))
    print("\n".join(lineas_del_error(resultado.stdout + resultado.stderr)))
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
