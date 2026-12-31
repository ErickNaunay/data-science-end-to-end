# 03.2 Contenedores con Docker

> Objetivo: empaquetar un script con todo lo que necesita en una imagen de Docker que se pueda reproducir, y conservar lo que produce cuando el contenedor termina.

**Lectura previa:** ["Ten simple rules for writing Dockerfiles for reproducible data science"](https://journals.plos.org/ploscompbiol/article?id=10.1371/journal.pcbi.1008316), Nüst y otros, PLOS Computational Biology, 2020. Lee la introducción y las reglas 2, 5, 7 y 9.

**Referencia:** [Building best practices (Docker)](https://docs.docker.com/build/building/best-practices/).

## Contexto

Un `requirements.txt` fija las librerías de Python. No dice qué versión de Python usar ni qué librerías del sistema operativo hacen falta. Por eso un proyecto corre en una máquina y falla en otra.

| Concepto | Qué es |
|---|---|
| Imagen | El paquete: sistema base, librerías, código y comando. No cambia |
| Contenedor | Una ejecución de esa imagen. Lo que escribe adentro se pierde al borrarlo |
| Dockerfile | Las instrucciones para construir la imagen |
| Volumen | Una carpeta que vive fuera del contenedor |

### Caché

Docker construye por capas y reutiliza las que no cambiaron. Cuando una instrucción cambia, se repite esa y todas las que siguen. Por eso va primero lo que casi nunca cambia: base, librerías del sistema, dependencias de Python y, al final, el código.

### Librerías del sistema

`pip` instala paquetes de Python. Algunos llaman a programas o librerías del sistema que `pip` no trae, como `libgomp1` para LightGBM. Se instalan en la imagen con `apt-get`. Copiar el `requirements.txt` otra vez no lo arregla.

### Volúmenes

| Tipo | Comando | Uso |
|---|---|---|
| Carpeta de tu máquina | `-v "$PWD/datos:/app/datos:ro"` | Entregar datos y recoger resultados. `:ro` evita que el contenedor los cambie |
| Volumen con nombre | `-v corridas:/app/historial` | Conservar estado entre ejecuciones. Lo administra Docker |

`docker run --rm` borra el contenedor al terminar. Lo que quedó en un volumen se conserva.

## Preparación

En el Codespace, Docker ya está instalado. Compruébalo con `docker run --rm hello-world`. En tu laptop, instala [Docker Desktop](https://www.docker.com/products/docker-desktop/).

## Ejercicio 1: imagen de un modelo de ventas

**Carpeta:** [`starter/ejercicio1/`](./starter/ejercicio1/). `entrenar.py` lee `datos/ventas.csv`, entrena un modelo con LightGBM, lo guarda en `salida/` y agrega una línea a `historial/corridas.csv`.

```
cd laboratorios/03.2-contenedores-docker/starter/ejercicio1
docker build -t ventas .
```

1. Cambia una línea de `entrenar.py` y construye otra vez. `pip install` se repite. Reordena el Dockerfile (`TODO 1`).
2. Corre `docker run --rm ventas python entrenar.py`. Falla con `libgomp.so.1: cannot open shared object file`. Instala la librería del sistema (`TODO 2`).
3. Corre `docker run --rm ventas`. No imprime nada, porque la imagen no dice qué ejecutar (`TODO 3`).
4. Los datos no están en la imagen: `.dockerignore` los deja fuera. Entrégalos con un volumen y recoge el modelo en tu carpeta:

```
docker run --rm -v "$PWD/datos:/app/datos:ro" -v "$PWD/salida:/app/salida" ventas
```

5. Corre el comando dos veces. El historial siempre dice 1, porque se pierde con cada contenedor. Agrega `-v corridas:/app/historial` y córrelo dos veces más.

## Ejercicio 2: Dockerfile, caché y librería del sistema

**Carpeta:** [`starter/ejercicio2/`](./starter/ejercicio2/). `diagrama.py` dibuja cuántos clientes hay por ciudad. Usa el programa `dot`, que se instala con `apt-get`.

1. Elige la imagen base (`TODO 1`).
2. Fija la carpeta de trabajo e instala `graphviz` (`TODO 2`).
3. Instala las dependencias y copia el código, en el orden que aprovecha la caché (`TODO 3`).
4. Define el comando por defecto (`TODO 4`). Construye la imagen con el nombre `clientes` y córrela con volúmenes para `datos/` y `salida/`.
5. Con la misma imagen, corre `python contar_filas.py`.

Comprueba con `bash comprobar.sh`.

## Ejercicio 3: volúmenes y archivos que persisten

**Carpeta:** [`starter/ejercicio3/`](./starter/ejercicio3/). `sumar_pedidos.py` suma los pedidos de los archivos que todavía no leyó, y anota en `estado/` cuáles ya procesó. El Dockerfile está completo. Los cambios van en `correr.sh`.

```
docker build -t sumar-pedidos .
bash correr.sh
```

1. Entrega `datos/` en solo lectura (`TODO 1`).
2. Conserva `estado/` en un volumen con nombre, `pedidos-estado` (`TODO 2`). La segunda ejecución debe decir que no hay archivos nuevos.
3. Recoge `salida/total.txt` en tu carpeta (`TODO 3`).
4. Copia `pedidos-2026-09-04.csv` a `datos/` y corre otra vez. Procesa un solo archivo y no reconstruyes la imagen.
5. Abre `salida/total.txt`. El monto es el de los cuatro archivos, aunque la última ejecución leyó uno solo: el estado guarda el monto de cada archivo que ya procesó.

Comprueba con `bash comprobar.sh`.

## Preguntas

**1.** Un Dockerfile tiene, en este orden: `FROM`, `WORKDIR`, `COPY requirements.txt .`, `RUN pip install -r requirements.txt`, `COPY modelos/ modelos/`, `COPY app.py .` y `CMD`. Alguien reemplaza un archivo dentro de `modelos/`. ¿Qué se ejecuta otra vez?

- A) Solo `COPY modelos/`, porque las otras capas no usan ese archivo.
- B) Todo desde `COPY requirements.txt`, porque cambió una carpeta del proyecto.
- C) `COPY modelos/` y lo que sigue, porque una capa nueva invalida las siguientes.
- D) Nada, porque el texto del Dockerfile es el mismo que en la versión anterior.

<details><summary>Respuesta</summary>

**C.** Docker compara el contenido que se copia, no solo el texto de la instrucción. Las dependencias quedan antes y salen de la caché.

</details>

**2.** `import cv2` falla en producción con `libGL.so.1: cannot open shared object file`. En la laptop funciona y las versiones de `requirements.txt` son iguales. ¿Qué arregla la causa?

- A) Instalar con `apt-get`, en la imagen, el paquete del sistema que trae esa librería.
- B) Fijar la versión de `opencv-python` y volver a instalar en producción.
- C) Crear un entorno virtual en producción con la misma versión de Python.
- D) Copiar a producción la carpeta donde pip instaló los paquetes en la laptop.

<details><summary>Respuesta</summary>

**A.** `libGL.so.1` es del sistema operativo. La laptop la tenía por otra razón y nadie lo había anotado. En la imagen queda escrito.

</details>

**3.** Un contenedor escribe `reporte.csv` en `/app/salida`. Se corre con `docker run --rm imagen` y el archivo no aparece. ¿Qué cambias?

- A) Quitar `--rm` y copiar el archivo desde el contenedor cada vez.
- B) Montar una carpeta de la máquina en `/app/salida` al correrlo.
- C) Agregar `COPY reporte.csv .` al final del Dockerfile.
- D) Escribir el archivo en `/tmp`, que Docker conserva entre ejecuciones.

<details><summary>Respuesta</summary>

**B.** El archivo existe dentro del contenedor y se borra con él. Quitar `--rm` deja contenedores acumulados y un paso manual.

</details>

**4.** Un proceso guarda en `/app/estado` hasta dónde leyó. ¿Qué pasa si se corre cada noche sin un volumen?

- A) La segunda noche falla, porque la carpeta ya existe en la imagen.
- B) Continúa donde quedó, porque la imagen guarda lo que escribió el contenedor.
- C) Se salta los archivos nuevos, porque el estado queda bloqueado por el anterior.
- D) Procesa todo desde el inicio, porque cada contenedor empieza con el estado vacío.

<details><summary>Respuesta</summary>

**D.** La imagen no cambia con lo que hace un contenedor. Si el proceso suma o inserta filas, además va a duplicar resultados.

</details>

**5.** ¿Por qué conviene `FROM python:3.11-slim` y no `FROM python`?

- A) Porque sin versión la base cambia con el tiempo y la misma receta da otra imagen.
- B) Porque `slim` incluye las librerías del sistema que usan los paquetes de datos.
- C) Porque sin versión Docker construye la imagen desde el código fuente de Python.
- D) Porque la versión permite que el contenedor use el Python instalado en la máquina.

<details><summary>Respuesta</summary>

**A.** `python` apunta a la versión más reciente. En un año puede traer otra y romper dependencias. `slim` pesa menos y justamente trae menos librerías del sistema.

</details>

**6.** La imagen de un proyecto pesa 6 GB porque incluye los datos. ¿Qué problema trae, además del tamaño?

- A) Que el contenedor no puede leer archivos que forman parte de la imagen.
- B) Que Docker borra los datos de la imagen después de la primera ejecución.
- C) Que hay que construir y publicar otra imagen cada vez que cambian los datos.
- D) Que la caché deja de funcionar para las instrucciones que van antes del código.

<details><summary>Respuesta</summary>

**C.** El código y los datos cambian a ritmos distintos. Con un volumen, la misma imagen procesa los datos de cada día. Y si la imagen se publica, los datos se publican con ella.

</details>

## Entrega

Los ejercicios 2 y 3: el `Dockerfile`, el `correr.sh` y la salida de cada `comprobar.sh` en el mensaje del pull request.
