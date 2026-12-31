#!/usr/bin/env bash
# Comprobacion del ejercicio 3. Correla desde esta carpeta: bash comprobar.sh
# Usa tu correr.sh con un volumen vacio y agrega un archivo de prueba, que
# borra al final. No la modifiques.

paso() { if eval "$2" > /dev/null 2>&1; then echo "Paso $1: OK"; else echo "Paso $1: revisa"; fi; }

extra="datos/pedidos-comprobacion.csv"
rm -f "$extra" salida/total.txt
docker volume rm pedidos-estado > /dev/null 2>&1

primera=$(bash correr.sh 2>&1)
segunda=$(bash correr.sh 2>&1)
hay=$(ls datos/pedidos-*.csv | wc -l | tr -d ' ')

paso 1 '[[ "$primera" == *"Archivos nuevos: $hay."* ]] && grep -q -E "/app/datos:ro" correr.sh'
paso 2 '[[ "$segunda" == *"Archivos nuevos: 0. Archivos en total: $hay."* ]]'
paso 3 '[ -s salida/total.txt ]'

printf 'pedido_id,monto\n900,10.00\n' > "$extra"
tercera=$(bash correr.sh 2>&1)
paso 4 '[[ "$tercera" == *"Archivos nuevos: 1."* ]]'
esperado=$(awk -F, 'FNR > 1 { s += $2 } END { printf "%.2f", s }' datos/pedidos-*.csv)
paso 5 '[ "$(cat salida/total.txt)" = "$esperado" ]'
rm -f "$extra"
docker volume rm pedidos-estado > /dev/null 2>&1
