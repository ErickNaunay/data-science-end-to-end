#!/usr/bin/env bash
# Comprobacion del ejercicio 2. Correla desde esta carpeta, despues de
# construir y correr tu imagen: bash comprobar.sh
# No la modifiques.

paso() { if eval "$2" > /dev/null 2>&1; then echo "Paso $1: OK"; else echo "Paso $1: revisa"; fi; }
linea() { grep -n -E "$1" Dockerfile | head -1 | cut -d: -f1; }

req=$(linea "^COPY requirements\.txt")
pip=$(linea "^RUN pip install")
codigo=$(linea "^COPY (\.|.*\.py)")

paso 1 'grep -q -E "^FROM python:3\.11" Dockerfile'
paso 2 'grep -v "^#" Dockerfile | grep -q -E "apt-get install.* graphviz"'
paso 3 '[ "$req" -lt "$pip" ] && [ "$pip" -lt "$codigo" ]'
paso 4 'grep -q -E "^CMD.*diagrama\.py" Dockerfile && [ -s salida/clientes_por_ciudad.svg ]'
paso 5 '[ "$(cat salida/conteo.txt)" = "8" ]'
