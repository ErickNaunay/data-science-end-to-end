#!/usr/bin/env bash
# Comprobacion del ejercicio 3. Correla desde esta carpeta, con la variable
# TF_VAR_clave definida: bash comprobar.sh
# No la modifiques.

paso() { if eval "$2" > /dev/null 2>&1; then echo "Paso $1: OK"; else echo "Paso $1: revisa"; fi; }
ver() { docker inspect -f "$1" clinica-base; }

paso 1 '[[ "$(ver "{{range .Mounts}}{{.Name}}{{end}}")" == *clinica-datos* ]]'
paso 2 '[ "$(ver "{{.HostConfig.Memory}}")" = "268435456" ]'
paso 3 '[ "$(ver "{{.State.Health.Status}}")" = "healthy" ]'
paso 4 'grep -q -E "memory .*1024 -> 256" plan_cambio_manual.txt'
paso 5 '[ "$(ver "{{(index (index .HostConfig.PortBindings \"5432/tcp\") 0).HostPort}}")" = "5435" ] && docker exec clinica-base sh -c "PGPASSWORD=\$POSTGRES_PASSWORD psql -h localhost -U clinica -d clinica -tAc \"SELECT count(*) FROM pacientes\"" | grep -q "^2$"'
paso 6 'grep -q -E "external *= *5435" main.tf && terraform plan -detailed-exitcode'
