#!/usr/bin/env bash
# Comprobacion de los ejercicios 2 y 3. No la modifiques.
# Uso: bash comprobar.sh ejercicio2   (o ejercicio3)

cd "$HOME/practica-git/$1" 2>/dev/null || { echo "No encuentro $HOME/practica-git/$1"; exit 1; }

paso() { if eval "$2" > /dev/null 2>&1; then echo "Paso $1: OK"; else echo "Paso $1: revisa"; fi; }

if [ "$1" = "ejercicio2" ]; then
    paso 1 'git show-ref --verify refs/heads/festivos'
    # Dos commits propios en la rama, con mensajes que digan algo.
    paso 2 '[ "$(git log festivos --no-merges --format="%an|%s" | grep -v "^luis|" | grep -v -i -E "\|(fix|cambios?|update|wip|avance)$" | awk -F"|" "length(\$2) >= 12" | wc -l)" -ge 2 ]'
    paso 3 'git merge-base --is-ancestor festivos main'
    paso 4 'git merge-base --is-ancestor luis/ventana-corta main && ! git grep -q -E "^(<<<<<<<|=======|>>>>>>>)" main'
    paso 5 'git switch -q main && [ -z "$(git status --porcelain)" ] && python3 pronostico.py | grep -q ": 156.3"'
elif [ "$1" = "ejercicio3" ]; then
    paso 1 '! git grep -q "tok-practica" && grep -q "os.environ" descargar.py'
    paso 2 'git check-ignore -q .env && ! git ls-files --error-unmatch .env'
    paso 3 'git ls-files --error-unmatch .env.example && ! grep -q "tok-practica" .env.example'
    paso 4 'git check-ignore -q datos/clientes.csv && ! git ls-files --error-unmatch datos/clientes.csv && [ -f datos/clientes.csv ]'
    paso 5 'TOKEN=abc python3 descargar.py | grep -q "3 caracteres"'
fi
