#!/usr/bin/env bash
# Sube a Kestra un flow y los scripts que necesita, como archivos de su
# namespace. Si el flow ya existe, lo actualiza.
#
# Uso, desde la carpeta del ejercicio:
#     bash ../subir_a_kestra.sh <flow.yml> <script.py> [otro.py ...]
#
# No lo modifiques.

set -e
KESTRA=${KESTRA:-http://localhost:8080/api/v1/main}
USUARIO=admin@kestra.io:Admin1234

flow=$1
shift

if ! curl -sf -u "$USUARIO" "$KESTRA/flows/search" > /dev/null; then
    echo "Kestra no responde en $KESTRA. Levantalo con docker compose up -d desde starter/ y espera unos 30 segundos."
    exit 1
fi

# Sube el flow. Si Kestra lo rechaza, muestra el motivo: un namespace en
# mayusculas, una tarea mal escrita o un YAML con la sangria corrida.
subir_flow() {  # subir_flow <metodo> <url>
    respuesta=$(curl -s -w '\n%{http_code}' -u "$USUARIO" -X "$1" -H "Content-Type: application/x-yaml" \
        --data-binary @"$flow" "$2")
    codigo=${respuesta##*$'\n'}
    if [ "$codigo" -ge 300 ]; then
        echo "Kestra rechazo el flow $flow (HTTP $codigo):"
        echo "${respuesta%$'\n'*}"
        exit 1
    fi
}

id=$(grep -E '^id:' "$flow" | awk '{print $2}')
namespace=$(grep -E '^namespace:' "$flow" | awk '{print $2}')

for archivo in "$@"; do
    curl -sf -u "$USUARIO" -X POST "$KESTRA/namespaces/$namespace/files?path=/$(basename "$archivo")" \
        -F "fileContent=@$archivo" > /dev/null
    echo "Archivo $archivo subido al namespace $namespace"
done

if curl -sf -u "$USUARIO" "$KESTRA/flows/$namespace/$id" > /dev/null; then
    subir_flow PUT "$KESTRA/flows/$namespace/$id"
    echo "Flow $namespace.$id actualizado"
else
    subir_flow POST "$KESTRA/flows"
    echo "Flow $namespace.$id creado"
fi
