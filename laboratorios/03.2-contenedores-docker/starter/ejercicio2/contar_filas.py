from pathlib import Path

ENTRADA = Path("datos/clientes.csv")
SALIDA = Path("salida/conteo.txt")

if __name__ == "__main__":
    filas = len(ENTRADA.read_text().splitlines()) - 1
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(f"{filas}\n")
    print(f"{filas} clientes. Guardado en {SALIDA}")
