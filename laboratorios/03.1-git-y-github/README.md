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

Un commit debe tener un solo cambio y un mensaje que diga qué cambió y por qué. "Quita Navidad del promedio" sirve. "fix" obliga a abrir el código para saber qué pasó.

### Conflicto

Git une solo los cambios que no se cruzan. Si dos ramas cambian las mismas líneas o líneas vecinas, se detiene y las marca:

```
<<<<<<< HEAD
VENTANA_DIAS = 5
FESTIVOS = ["2026-12-25"]
=======
VENTANA_DIAS = 3
FESTIVOS = []
>>>>>>> luis/ventana-corta
```

Arriba está tu versión y abajo la que llega. Escribes cómo debe quedar, borras las marcas, corres el código y haces commit. Quedarte con un lado completo puede borrar el trabajo de la otra persona.

### Lo que no se sube

- **Credenciales.** Van en un archivo `.env`, que está en `.gitignore`. El código las lee con `os.environ`. En el repositorio queda un `.env.example` con los nombres y sin los valores.
- **Datos.** Pesan, cambian y pueden tener información de personas. En el repositorio queda el script que los trae.

Borrar una clave en un commit nuevo no la quita del historial. Si ya la subiste, lo primero es anularla en el servicio y crear otra.

### Trabajo en equipo

1. Creas un **issue** con la tarea y lo pones en el tablero del proyecto.
2. Abres una rama para esa tarea.
3. Haces commits y subes la rama.
4. Abres un **pull request** que explica qué cambia y cómo probarlo. Si escribes `Closes #4`, el issue 4 se cierra al unirlo.
5. Otra persona revisa. Corriges en la misma rama y se une.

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

**1.** Dos personas cambian el mismo archivo en ramas distintas. Una cambia la línea 4 y la otra la línea 90. ¿Qué pasa al unir las dos?

- A) Git se detiene, porque el archivo tiene dos versiones.
- B) Git conserva la versión del último commit y descarta la otra.
- C) Git crea una copia del archivo por cada una de las ramas.
- D) Git une los dos cambios, porque no tocan las mismas líneas.

<details><summary>Respuesta</summary>

**D.** El conflicto aparece cuando los cambios se cruzan en las mismas líneas o en líneas vecinas. Que Git los una no garantiza que el código funcione: hay que correrlo.

</details>

**2.** Alguien subió la contraseña de la base de datos y a los diez minutos la borró con otro commit. El repositorio es público. ¿Qué hace primero?

- A) Cambiar la contraseña en la base de datos.
- B) Agregar el archivo de la contraseña a `.gitignore`.
- C) Pasar el repositorio a privado y seguir trabajando.
- D) Hacer otro commit que confirme que ya no está.

<details><summary>Respuesta</summary>

**A.** La contraseña sigue en el historial y hay programas que buscan claves en repositorios públicos todo el tiempo. Hay que asumir que alguien la copió. Lo demás ayuda después.

</details>

**3.** `ventas.csv` ya está en el repositorio. Agregas `ventas.csv` a `.gitignore` y haces commit. El archivo sigue apareciendo en GitHub. ¿Por qué?

- A) Porque `.gitignore` tarda en aplicarse hasta el siguiente `git pull`.
- B) Porque `.gitignore` solo funciona con carpetas y no con archivos sueltos.
- C) Porque `.gitignore` solo evita agregar archivos nuevos, y ese ya se seguía.
- D) Porque hace falta escribir la ruta completa del archivo en tu computadora.

<details><summary>Respuesta</summary>

**C.** Hace falta `git rm --cached ventas.csv`. Deja de seguirlo y no lo borra de tu carpeta.

</details>

**4.** En un conflicto, alguien acepta siempre su propia versión para terminar rápido. ¿Qué puede pasar?

- A) Git rechaza el commit, porque exige combinar las dos versiones.
- B) La otra rama se borra y su autor tiene que crearla otra vez.
- C) El historial queda sin autor en las líneas que tenían conflicto.
- D) El cambio de la otra persona se pierde sin que nadie reciba un aviso.

<details><summary>Respuesta</summary>

**D.** El commit de la otra persona queda en el historial y su cambio ya no está en el archivo. Por eso se resuelve con las dos versiones a la vista y se corre el código al final.

</details>

**5.** ¿Qué pull request es más fácil de revisar?

- A) Uno por semana con todo el avance, para interrumpir menos al equipo.
- B) Uno con un solo cambio, que dice qué resuelve y cómo probarlo.
- C) Uno sin descripción, para que quien revisa lea el código sin prejuicios.
- D) Uno que ya se unió a `main`, para que el revisor vea el resultado.

<details><summary>Respuesta</summary>

**B.** Un cambio pequeño se entiende completo. Con 40 archivos, quien revisa termina aprobando sin leer.

</details>

**6.** Un modelo da resultados distintos a los del informe de hace un mes. ¿Qué permite volver exactamente al código de ese informe?

- A) La fecha de modificación de los archivos en la carpeta.
- B) El nombre de la rama donde se trabajó ese mes.
- C) El commit o el tag que se anotó en el informe.
- D) El número del último pull request que se unió.

<details><summary>Respuesta</summary>

**C.** Una rama sigue avanzando. El commit y el tag señalan una versión fija. En la clase 10.2, MLflow guarda ese commit en cada experimento.

</details>

## Entrega

El enlace de tu pull request del ejercicio 3, ya unido, y la salida de `comprobar.sh` de los ejercicios 2 y 3 pegada en su descripción.
