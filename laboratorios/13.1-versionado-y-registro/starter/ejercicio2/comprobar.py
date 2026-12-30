"""python comprobar.py     imprime OK o revisa por cada paso. No lo modifiques.

Usa un modelo de prueba con un nombre nuevo cada vez, asi no toca tu registro.
"""

import logging
import uuid

import mlflow
import numpy as np
from sklearn.dummy import DummyClassifier

import ciclo_fraude as cf

logging.getLogger("mlflow").setLevel(logging.ERROR)
cf.NOMBRE = "comprobacion-" + uuid.uuid4().hex[:8]
mlflow.set_experiment("comprobaciones")
modelo = DummyClassifier().fit([[0], [1]], [0, 1])


def comprobar(numero, prueba):
    try:
        correcto = bool(prueba())
    except Exception:
        correcto = False
    print(f"Paso {numero}: {'OK' if correcto else 'revisa'}")


def etiquetas(version):
    return cf.cliente.get_model_version(cf.NOMBRE, str(version)).tags


def paso_2():
    vacio = cf.version_de("champion")
    cf.cliente.set_registered_model_alias(cf.NOMBRE, "prueba", "2")
    return vacio is None and cf.version_de("prueba") == 2


def paso_3():
    azar = np.random.default_rng(0)
    clara = cf.intervalo_de_mejora(azar.normal(3, 1, 400), azar.normal(1, 1, 400))
    nula = cf.intervalo_de_mejora(azar.normal(1, 1, 400), azar.normal(1, 1, 400))
    return 1.7 < clara[0] < 2 < clara[1] < 2.3 and nula[0] < 0 < nula[1]


comprobar(1, lambda: [cf.registrar(modelo, f"prueba-{i}", 100.0 - i) for i in range(3)] == [1, 2, 3])
comprobar(2, paso_2)
comprobar(3, paso_3)
comprobar(4, lambda: [cf.promover(1, None), cf.promover(2, (-0.1, 0.4)), cf.promover(3, (0.1, 0.4))] == [True, False, True] and cf.version_de("champion") == 3 and cf.version_de("anterior") == 1)
comprobar(5, lambda: etiquetas(1).get("comparada_con") == "ninguna" and etiquetas(2).get("decision") == "rechazada" and etiquetas(3).get("comparada_con") == "1")
