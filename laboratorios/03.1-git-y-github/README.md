# 03.1 Git y GitHub para gestión de proyectos

> Objetivo: llevar el historial de un proyecto con Git y trabajar en equipo en GitHub, con ramas, pull requests y revisión, sin subir datos ni credenciales.

**Lectura previa:** ["Trunk-based development"](https://dora.dev/capabilities/trunk-based-development/), DORA, Google Cloud.

**Referencia:** [Pro Git, en español](https://git-scm.com/book/es/v2).

## Contexto

Git guarda versiones de tu proyecto. GitHub guarda una copia en la nube y agrega lo necesario para trabajar con otras personas.

| Concepto | Qué es | Comando |
|---|---|---|
| Commit | Una versión del proyecto, con autor, fecha y mensaje | `git add archivo` y `git commit -m "..."` |
| Rama | Una línea de trabajo separada de `main` | `git switch -c nombre` |
| Merge | Une los cambios de una rama en otra | `git merge nombre` |
| Remoto | La copia en GitHub | `git push` y `git pull` |
| Pull request | Un pedido para unir tu rama, con revisión | Desde la página de GitHub |

La rama principal del repositorio de práctica se llama `main`. La de tu fork se llama `master`.

Cada commit debe tener un solo cambio y un mensaje que diga qué cambió. "Quita Navidad del promedio" se entiende. Con "fix", hay que abrir el código para saber qué pasó.

### Conflicto

Si dos ramas cambian partes distintas de un archivo, Git junta los cambios solo. Si cambian las mismas líneas, o líneas vecinas, se detiene y te muestra las dos versiones:

```
<<<<<<< HEAD
VENTANA_DIAS = 5
FESTIVOS = ["2026-12-25"]
=======
VENTANA_DIAS = 3
FESTIVOS = []
>>>>>>> luis/ventana-corta
```

Arriba está tu versión y abajo la de la otra rama. Escribe cómo debe quedar, borra las marcas, corre el código y haz commit. Si te quedas con un solo lado sin leer el otro, puedes borrar el trabajo de tu compañero.

### Lo que no se sube

- **Credenciales.** Van en un archivo `.env`, que está en `.gitignore`. El código las lee con `os.environ`. En el repositorio queda un `.env.example` con los nombres y sin los valores.
- **Datos.** Pesan, cambian y pueden tener información de personas. En el repositorio queda el script que los trae.

Si subiste una clave y la borras con otro commit, sigue en el historial. Lo primero es anularla en el servicio donde se usa y crear otra.

### Trabajo en equipo

1. Creas un **issue** con la tarea y lo pones en el tablero del proyecto.
2. Abres una rama para esa tarea.
3. Haces commits y subes la rama.
4. Abres un **pull request** que explica qué cambia y cómo probarlo. Si escribes `Closes #4`, el issue 4 se cierra al unirlo.
5. Otra persona revisa. Corriges en la misma rama y se une.

### Staging y cómo deshacer un cambio

`git add` pone un archivo en staging, que es la lista de lo que va a entrar en el próximo commit. Lo que no agregaste se queda en tu carpeta.

| Situación | Comando | Qué hace |
|---|---|---|
| Agregaste un archivo sin querer | `git restore --staged archivo` | Lo saca de staging y conserva el cambio |
| El último commit está mal y no lo subiste | `git commit --amend` | Reemplaza ese commit |
| El commit ya está en GitHub | `git revert <commit>` | Crea otro commit que lo deshace |

Si otras personas usan la rama, deshaz con `revert`. Los comandos que cambian el historial, como `--amend` o `git reset`, dejan a tus compañeros con una versión distinta a la tuya.

Una rama cambia con cada commit nuevo. Si necesitas volver a una versión exacta, anota el número del commit o ponle un nombre con `git tag`.

## Preparación

La práctica corre en repositorios separados, para que puedas equivocarte sin tocar tu fork. Desde esta carpeta:

```
cd starter
bash crear_practica.sh ejercicio1
```

Hace lo mismo con `ejercicio2` y `ejercicio3`. Cada uno queda en `~/practica-git/`.

## Ejercicio 1: precio máximo de un reporte de ventas

**Repositorio:** `~/practica-git/ejercicio1`. Ana subió el precio máximo a 800 en su rama.

1. Lee el historial con `git log --oneline --graph --all` y revisa qué cambió Ana con `git diff main ana/precio-maximo`.
2. Crea la rama `precio-maximo` y haz dos commits: el precio pasa a 650, y los precios negativos se descartan.
3. Une tu rama a `main` y después la de Ana. Aparece el conflicto. Resuélvelo con el precio de Ana y tu filtro de negativos, y corre `python3 limpiar.py`.
4. Saca la clave de `conexion.py`: el código la lee con `os.environ`, el valor va en `.env`, `.env` va en `.gitignore` y el nombre queda en `.env.example`.
5. Busca la clave en el historial con `git log -S clave-demo`. Sigue ahí: hay que anularla y crear otra.
6. Saca `ventas.csv` del repositorio sin borrarlo de tu carpeta, con `git rm --cached`.
7. En tu fork, crea un issue, agrégalo a un tablero y abre un pull request que lo cierre. Otra persona lo revisa antes de unirlo.

## Ejercicio 2: ramas y un conflicto

**Repositorio:** `~/practica-git/ejercicio2`. El script calcula el pronóstico de ventas. Luis bajó la ventana a 3 días en su rama.

1. Crea la rama `festivos`.
2. Haz dos commits con mensajes claros. En el primero, agrega `"2026-12-25"` a `FESTIVOS`. En el segundo, cambia `VENTANA_DIAS` a 5.
3. Une `festivos` a `main`.
4. Une `luis/ventana-corta` a `main` y resuelve el conflicto. Queda la ventana de Luis y tu lista de festivos.
5. Corre `python3 pronostico.py` y haz el commit de la unión.

Comprueba con `bash comprobar.sh ejercicio2`, desde `starter/`.

## Ejercicio 3: credenciales y pull request

**Repositorio:** `~/practica-git/ejercicio3`. Marta subió un token y una lista de clientes.

1. Saca el token de `descargar.py`. El código debe leerlo de la variable de entorno `TOKEN`.
2. Guarda el token en `.env` y evita que se suba.
3. Agrega un `.env.example` con el nombre de la variable y sin el valor.
4. Saca `datos/` del repositorio sin borrar los archivos de tu carpeta. Haz commit.
5. Corre `TOKEN=abc python3 descargar.py`.

Comprueba con `bash comprobar.sh ejercicio3`. Después, en tu fork:

6. Crea un issue llamado "Resolver la clase 03.1". En un fork, los issues se activan en **Settings → Features**.
7. Abre la rama `clase-03.1` y agrega el archivo `respuesta.md` en esta carpeta. Explica en cinco líneas qué debe hacer Marta con el token que ya subió, en qué orden y por qué.
8. Abre un pull request que cierre el issue. **Revisa que la base sea tu fork**, porque GitHub propone por defecto el repositorio del curso.
9. Pide a un compañero que deje al menos un comentario. Responde con un commit y une el pull request.

## Preguntas

**1.** Ana y Luis trabajan en ramas distintas y cambian el mismo archivo. Ana cambia la línea 4 y Luis la línea 90. Los dos unen su rama a `main` y Git no marca ningún conflicto. ¿Ya puedes estar seguro de que el código funciona?

- A) Sí, porque Git habría avisado si un cambio dañara el otro.
- B) No. Git juntó los dos cambios, pero hay que correr el código para saber si funcionan juntos.
- C) No, porque si no hubo conflicto es que uno de los dos trabajaba con una versión vieja del archivo.
- D) No, porque Git guardó solo el cambio de la última persona que unió su rama.

<details><summary>Respuesta</summary>

**B.** Git compara texto. Une los cambios si no tocan las mismas líneas ni líneas vecinas. Si Ana cambió el nombre de una función y Luis la usa en la línea 90 con el nombre viejo, no hay conflicto y el código falla.

</details>

**2.** Alguien sube la contraseña de la base de datos a un repositorio público. A los diez minutos se da cuenta y la borra con otro commit. ¿Qué hay que hacer primero?

- A) Cambiar la contraseña en la base, porque la anterior sigue en el historial y alguien pudo copiarla.
- B) Borrar ese commit del historial, porque mientras exista cualquiera puede encontrar la contraseña.
- C) Agregar el archivo a `.gitignore`, para que la contraseña no se vuelva a subir por error.
- D) Pasar el repositorio a privado, porque así nadie más puede ver los commits anteriores.

<details><summary>Respuesta</summary>

**A.** Hay programas que buscan claves en repositorios públicos todo el tiempo, y diez minutos les alcanzan. Las otras tres acciones ayudan después. Ninguna le quita la contraseña a quien ya la copió.

</details>

**3.** Modificaste `limpieza.py` y `grafico.py`. Corres `git add limpieza.py` y `git commit -m "Quita precios negativos"`. Después corres `git push`. ¿Qué ve tu compañera en GitHub?

- A) El cambio de `limpieza.py`, y el de `grafico.py` como un archivo pendiente de confirmar.
- B) Los dos cambios, porque `git push` envía todo lo que modificaste desde el último commit.
- C) Ninguno, porque falta que alguien apruebe un pull request para que los commits aparezcan.
- D) El cambio de `limpieza.py`. El de `grafico.py` sigue solo en tu carpeta.

<details><summary>Respuesta</summary>

**D.** Al remoto solo llegan los commits, y en el commit entra solo lo que pasó por staging. `grafico.py` nunca se agregó. Un pull request sirve para unir ramas, no para que un commit se vea en GitHub.

</details>

**4.** Hiciste un commit que daña el cálculo de ventas y ya hiciste `git push` a una rama que usan tres personas. ¿Cómo lo deshaces sin complicar a los demás?

- A) Con `git restore`, que devuelve los archivos a como estaban en GitHub.
- B) Con `git reset --hard` al commit anterior y un push forzado, para que el error desaparezca del historial.
- C) Con `git revert`, que crea otro commit que deshace el cambio.
- D) Con `git commit --amend`, que corrige el último commit sin que quede registro del error.

<details><summary>Respuesta</summary>

**C.** Tus compañeros ya tienen ese commit. `reset` y `amend` reescriben el historial y los dejan con una versión que ya no coincide. `restore` solo cambia los archivos de tu carpeta.

</details>

**5.** El archivo `ventas.csv` ya está en el repositorio. Lo agregas a `.gitignore`, haces commit y push, y el archivo sigue en GitHub. ¿Por qué?

- A) Porque el commit incluyó `.gitignore` y no el archivo borrado, que hay que eliminar a mano de la carpeta.
- B) Porque `.gitignore` solo evita que se agreguen archivos nuevos, y Git ya estaba siguiendo ese.
- C) Porque el cambio en `.gitignore` se aplica recién cuando los demás hacen `git pull`.
- D) Porque `.gitignore` funciona en tu máquina, y en GitHub hay que configurarlo por separado.

<details><summary>Respuesta</summary>

**B.** Hay que decirle a Git que deje de seguirlo con `git rm --cached ventas.csv`. Ese comando lo saca del repositorio y no lo borra de tu carpeta. Las versiones anteriores siguen en el historial.

</details>

**6.** Un modelo entrega hoy un resultado distinto al que apareció en el informe de hace un mes. El informe dice: "Código en la rama `experimento-ventas`". ¿Con ese dato puedes recuperar el código exacto?

- A) Sí, si nadie la unió a `main`, porque una rama que no se une no cambia.
- B) Sí, porque una rama conserva la versión del código que tenía el día en que se escribió el informe.
- C) No, porque el código exacto solo se recupera con la fecha de modificación de los archivos.
- D) No, porque la rama siguió avanzando. Hacía falta anotar el commit o crear un tag.

<details><summary>Respuesta</summary>

**D.** Una rama apunta siempre a su último commit. Si alguien siguió trabajando ahí, hoy muestra otra cosa. El commit y el tag señalan una versión fija, y por eso MLflow guarda el commit en cada experimento.

</details>

## Entrega

El enlace de tu pull request del ejercicio 3, ya unido, y la salida de `comprobar.sh` de los ejercicios 2 y 3 pegada en su descripción.
