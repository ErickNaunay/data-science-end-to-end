#!/usr/bin/env bash
# Crea un repositorio de practica con historial, fuera del repositorio del
# curso. Uso: bash crear_practica.sh ejercicio1   (o ejercicio2, ejercicio3)
set -e

nombre="$1"
destino="$HOME/practica-git/$nombre"

if [[ ! "$nombre" =~ ^ejercicio[123]$ ]]; then
    echo "Uso: bash crear_practica.sh ejercicio1 | ejercicio2 | ejercicio3"
    exit 1
fi
if [ -e "$destino" ]; then
    echo "Ya existe $destino. Muevelo o borralo si quieres empezar de nuevo."
    exit 1
fi

como() {  # como <persona> <mensaje>: hace commit de todo a nombre de alguien
    git add -A
    git -c user.name="$1" -c user.email="$1@practica.local" commit -q -m "$2"
}

mkdir -p "$destino"
cd "$destino"
git init -q -b main

if [ "$nombre" = "ejercicio1" ]; then
    printf 'id,producto,precio\n1,cafe,4.5\n2,laptop,720\n3,te,-3\n4,monitor,610\n5,silla,890\n' > ventas.csv
    cat > limpiar.py <<'PY'
import csv

PRECIO_MAXIMO = 500

with open("ventas.csv") as archivo:
    ventas = [f for f in csv.DictReader(archivo) if float(f["precio"]) <= PRECIO_MAXIMO]

print("Ventas validas:", len(ventas))
PY
    como ana "Agrega la limpieza de ventas"
    cat > conexion.py <<'PY'
CLAVE = "clave-demo-8841"

print("Conectando con una clave de", len(CLAVE), "caracteres")
PY
    como ana "Agrega la conexion a la base"
    git switch -q -c ana/precio-maximo
    sed -i.tmp 's/PRECIO_MAXIMO = 500/PRECIO_MAXIMO = 800/' limpiar.py && rm limpiar.py.tmp
    como ana "Sube el precio maximo a 800 por las laptops"
    git switch -q main
fi

if [ "$nombre" = "ejercicio2" ]; then
    printf 'fecha,ventas\n2026-12-21,120\n2026-12-22,131\n2026-12-23,164\n2026-12-24,210\n2026-12-25,40\n2026-12-26,95\n' > ventas.csv
    cat > pronostico.py <<'PY'
import csv

VENTANA_DIAS = 7
FESTIVOS = []

with open("ventas.csv") as archivo:
    filas = [f for f in csv.DictReader(archivo) if f["fecha"] not in FESTIVOS]

ultimas = [float(f["ventas"]) for f in filas[-VENTANA_DIAS:]]
print("Pronostico para manana:", round(sum(ultimas) / len(ultimas), 1))
PY
    como luis "Agrega el pronostico con promedio de 7 dias"
    git switch -q -c luis/ventana-corta
    sed -i.tmp 's/VENTANA_DIAS = 7/VENTANA_DIAS = 3/' pronostico.py && rm pronostico.py.tmp
    como luis "Usa los ultimos 3 dias porque diciembre cambia rapido"
    git switch -q main
fi

if [ "$nombre" = "ejercicio3" ]; then
    mkdir datos
    printf 'cliente,correo\n1,uno@example.com\n2,dos@example.com\n' > datos/clientes.csv
    cat > descargar.py <<'PY'
TOKEN = "tok-practica-5520"
URL = "https://example.com/clientes"

print("Descargando de", URL, "con un token de", len(TOKEN), "caracteres")
PY
    como marta "Agrega la descarga de clientes"
    printf '# Descarga de clientes\n\nCorre `python descargar.py`.\n' > README.md
    como marta "Explica como se corre"
fi

echo "Listo: $destino"
git log --oneline --graph --all
