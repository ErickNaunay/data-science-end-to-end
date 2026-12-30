"""python comprobar.py     imprime OK o revisa por cada paso. No lo modifiques."""

import pandas as pd

import retirada


def comprobar(numero, prueba):
    try:
        correcto = bool(prueba())
    except Exception:
        correcto = False
    print(f"Paso {numero}: {'OK' if correcto else 'revisa'}")


def tabla(modelo, completa=None):
    n = len(modelo)
    return pd.DataFrame({"costo_modelo": modelo, "costo_regla": [100] * n, "verdad_completa": completa or [1] * n})


REGLA = {"limite": 1.2, "semanas_seguidas": 3}
maquinas = pd.DataFrame({"id": ["m1", "m2", "m3"], "riesgo": [0.9, 0.2, 0.5], "dias_sin_revision": [3, 41, 30]})


def paso_1():
    c = retirada.leer_criterio()
    return c["limite"] == 1.2 and c["semanas_seguidas"] == 3 and all(len(c[k].split()) >= 2 for k in ["reemplazo", "decide"]) and len(c["se_entera"]) >= 1 and len(c["para_volver"].split()) >= 6


comprobar(1, paso_1)
comprobar(2, lambda: retirada.decidir(tabla([50, 300], [1, 0]), REGLA) == ["mantener", "esperar"])
comprobar(3, lambda: retirada.decidir(tabla([50, 130, 90, 130, 140, 150, 80]), REGLA) == ["mantener", "revisar", "mantener", "revisar", "revisar", "retirar", "retirar"])
comprobar(4, lambda: retirada.maquinas_a_revisar(maquinas, True) == ["m1", "m3"] and retirada.maquinas_a_revisar(maquinas, False) == ["m2", "m3"])
comprobar(5, lambda: [retirada.puede_volver([90] * 4, [100] * 4), retirada.puede_volver([90] * 3, [100] * 3), retirada.puede_volver([90, 90, 101, 90], [100] * 4)] == [True, False, False])
