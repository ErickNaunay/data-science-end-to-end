"""python comprobar.py     imprime OK o revisa por cada paso. No lo modifiques.

Dana costo_envios.py de cuatro formas, en una carpeta temporal, y corre tus
pruebas. Cada dano tiene que hacer fallar una de tus pruebas.
"""

import os
import shutil
import subprocess
import sys
import tempfile

import yaml

DANOS = [
    ("test_una_fila_por_envio_en_el_mismo_orden", "    return salida", '    return salida.sort_values("costo_estimado").reset_index(drop=True)'),
    ("test_linaje", '= version_modelo', '= "v1"'),
    ("test_el_peso_sube_el_costo", ".copy()", ".copy()\n    entrada[\"peso_kg\"] = entrada[\"peso_kg\"] / 1000"),
    ("test_el_refrigerado_cuesta_mas", ".copy()", ".copy()\n    entrada[\"tipo\"] = entrada[\"tipo\"].str.upper()"),
]


def pasa(prueba, codigo):
    with tempfile.TemporaryDirectory() as carpeta:
        for archivo in ["envios.csv", "test_costo_envios.py"]:
            shutil.copy(archivo, carpeta)
        with open(os.path.join(carpeta, "costo_envios.py"), "w") as archivo:
            archivo.write(codigo)
        orden = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"test_costo_envios.py::{prueba}"]
        return subprocess.run(orden, cwd=carpeta, capture_output=True).returncode == 0


original = open("costo_envios.py").read()
for numero, (prueba, antes, despues) in enumerate(DANOS, start=1):
    correcto = pasa(prueba, original) and not pasa(prueba, original.replace(antes, despues))
    print(f"Paso {numero}: {'OK' if correcto else 'revisa'}")

flujo = yaml.safe_load(open("pruebas-envios.yml"))
eventos = flujo.get("on", flujo.get(True)) or {}
texto = str(flujo["jobs"])
correcto = {"push", "pull_request"} <= set(eventos) and all(t in texto for t in ["3.11", "requirements.txt", "pytest", "ejercicio3"])
print(f"Paso 5: {'OK' if correcto else 'revisa'}")
