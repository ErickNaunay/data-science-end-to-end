#!/usr/bin/env bash
# Comprobacion del ejercicio 2. Correla desde esta carpeta con los servicios
# levantados: bash comprobar.sh
# Baja y vuelve a levantar los contenedores una vez. No la modifiques.

paso() { if eval "$2" > /dev/null 2>&1; then echo "Paso $1: OK"; else echo "Paso $1: revisa"; fi; }

paso 1 '! grep -q tienda123 docker-compose.yml && git check-ignore -q .env'
paso 2 'docker compose logs carga | grep -q "Filas en la tabla ventas: 12"'
paso 3 '[ "$(docker inspect -f "{{.State.Health.Status}}" "$(docker compose ps -q base)")" = "healthy" ]'
paso 4 'docker compose config | grep -q service_healthy'

docker compose down > /dev/null 2>&1
docker compose up -d --wait base > /dev/null 2>&1
paso 5 '[ "$(docker compose exec -T base sh -c "PGPASSWORD=\$POSTGRES_PASSWORD psql -h localhost -U tienda -d tienda -tAc \"SELECT count(*) FROM ventas\"")" = "12" ]'
