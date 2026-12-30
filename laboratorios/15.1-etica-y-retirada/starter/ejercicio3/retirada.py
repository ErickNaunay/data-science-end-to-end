"""Criterio de retirada de un modelo que decide que maquinas se revisan.

semanas.csv tiene el costo semanal con el modelo y el que habria tenido la regla
anterior (revisar cada maquina cada 30 dias). En la ultima semana faltan reportes de
fallas: verdad_completa es 0.

    python retirada.py
    python comprobar.py
"""

import json

import pandas as pd


def leer_criterio(ruta="criterio.json"):
    """TODO 1: completa criterio.json. limite es la proporcion entre el costo del modelo
    y el de la regla desde la que el modelo hace dano: 1.2. semanas_seguidas: 3. Escribe
    tambien el reemplazo, quien decide, quien se entera y que se pide para volver."""
    return json.load(open(ruta))


def decidir(semanas, criterio):
    """Devuelve la lista de decisiones, una por semana: "mantener", "revisar", "retirar"
    o "esperar"."""
    # TODO 2: "esperar" si la verdad no esta completa.
    # TODO 3: "revisar" si costo_modelo / costo_regla pasa el limite esa semana, y
    # "retirar" cuando ya van semanas_seguidas. Desde ahi todas son "retirar".
    return ["mantener"] * len(semanas)


def maquinas_a_revisar(maquinas, modelo_activo):
    """maquinas tiene riesgo y dias_sin_revision. Devuelve la lista de id."""
    # TODO 4: con el modelo activo, las de riesgo 0.5 o mas. Apagado, las de 30 dias o mas
    # sin revision.
    return None


def puede_volver(costos_nueva, costos_regla):
    """Las dos listas son de las mismas semanas, y la version nueva no las vio."""
    # TODO 5: vuelve si hay al menos 4 semanas y en todas cuesta menos que la regla.
    return None


if __name__ == "__main__":
    semanas = pd.read_csv("semanas.csv")
    semanas["proporcion"] = (semanas["costo_modelo"] / semanas["costo_regla"]).round(2)
    semanas["decision"] = decidir(semanas, leer_criterio())
    print(semanas.to_string(index=False))
