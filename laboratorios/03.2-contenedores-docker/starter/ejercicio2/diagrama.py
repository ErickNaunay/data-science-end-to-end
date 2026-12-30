from pathlib import Path

import graphviz
import pandas as pd

ENTRADA = "datos/clientes.csv"
SALIDA = "salida/clientes_por_ciudad"

if __name__ == "__main__":
    clientes = pd.read_csv(ENTRADA)
    diagrama = graphviz.Digraph(graph_attr={"rankdir": "LR"})
    for ciudad, grupo in clientes.groupby("ciudad"):
        diagrama.edge("clientes", ciudad, label=str(len(grupo)))
    Path("salida").mkdir(exist_ok=True)
    diagrama.render(SALIDA, format="svg", cleanup=True)
    print(f"Guardado en {SALIDA}.svg")
