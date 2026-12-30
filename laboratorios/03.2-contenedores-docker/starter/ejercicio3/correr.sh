#!/usr/bin/env bash
# Ejercicio 3: corre la imagen con los volumenes que necesita.
# Sin volumenes, el contenedor no ve los archivos y pierde lo que escribe.

# TODO 1: monta la carpeta datos/ en /app/datos, en solo lectura.
# TODO 2: monta un volumen con nombre, pedidos-estado, en /app/estado.
# TODO 3: monta la carpeta salida/ en /app/salida.
docker run --rm sumar-pedidos
