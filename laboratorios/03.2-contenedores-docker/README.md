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

### Contenedor y máquina virtual

Una máquina virtual lleva su propio sistema operativo completo. Un contenedor usa el kernel de la máquina donde corre y lleva solo lo que el programa necesita. Por eso arranca en segundos y ocupa menos memoria, y también por eso está menos aislado.

### Puertos

Un servicio que escucha en el puerto 8000 lo hace dentro del contenedor. Para entrar desde tu navegador hay que publicarlo:

```
docker run -p 8000:8000 imagen
```

El primer número es el puerto de tu máquina y el segundo, el del contenedor. `EXPOSE` en el Dockerfile solo deja escrito qué puerto usa la imagen.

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

**1.** Un Dockerfile tiene este orden: `FROM`, `WORKDIR`, `COPY requirements.txt .`, `RUN pip install -r requirements.txt`, `COPY modelos/ modelos/`, `COPY app.py .` y `CMD`. Alguien reemplaza un archivo dentro de `modelos/` y construye la imagen otra vez. ¿Qué se vuelve a ejecutar?

- A) Solo `COPY modelos/`, porque `app.py` no cambió y su capa se puede reutilizar.
- B) `COPY modelos/` y todo lo que sigue. La instalación de librerías sale de la caché.
- C) Todo desde `COPY requirements.txt`, porque cambió el contenido de la carpeta del proyecto.
- D) Nada, porque el texto del Dockerfile es igual al de la última vez que se construyó.

<details><summary>Respuesta</summary>

**B.** Docker revisa el contenido de lo que copia, no solo el texto de la instrucción. Cuando una capa cambia, las siguientes se construyen otra vez aunque sus archivos sean iguales. Por eso lo que cambia seguido va al final.

</details>

**2.** Un programa que procesa imágenes corre bien en tu laptop. En producción falla al importar la librería, con el mensaje `libGL.so.1: cannot open shared object file`. Las versiones de `requirements.txt` son las mismas. ¿Qué corrige la causa?

- A) Entrar al contenedor de producción con `docker exec` e instalar ahí el paquete que falta.
- B) Fijar en `requirements.txt` la versión exacta de la librería y volver a instalarla.
- C) Instalar en la imagen, con `apt-get`, el paquete del sistema operativo que trae `libGL.so.1`.
- D) Crear en producción un entorno virtual con la misma versión de Python que tu laptop.

<details><summary>Respuesta</summary>

**C.** `libGL.so.1` es del sistema operativo y pip no lo instala. Entrar al contenedor e instalarlo a mano funciona hasta que alguien lo reemplace: el arreglo se pierde porque no quedó en la imagen.

</details>

**3.** Un equipo tiene que correr 30 servicios pequeños en un servidor de 32 GB. Con una máquina virtual por servicio, la memoria alcanza para 12. Con contenedores, caben los 30. ¿Qué explica la diferencia?

- A) Los contenedores comparten el kernel del servidor. Cada máquina virtual carga su propio sistema operativo.
- B) Los contenedores comprimen la memoria de cada servicio. Las máquinas virtuales la usan sin comprimir.
- C) Los contenedores comparten las librerías de Python entre ellos. Cada máquina virtual instala las suyas.
- D) Los contenedores guardan sus datos en disco. Las máquinas virtuales cargan todo el disco en la memoria.

<details><summary>Respuesta</summary>

**A.** Doce sistemas operativos completos ocupan mucha memoria antes de correr un solo servicio. El precio de compartir el kernel es un aislamiento menor, y por eso las nubes separan a sus clientes con máquinas virtuales.

</details>

**4.** Levantas un servicio con `docker run modelo:v1`. Los registros dicen que escucha en el puerto 8000 y `docker ps` muestra el contenedor activo. En tu navegador, `localhost:8000` no responde. ¿Qué falta?

- A) Subir la imagen a un registro, porque el navegador solo puede abrir servicios publicados.
- B) Agregar `EXPOSE 8000` al Dockerfile, que abre ese puerto en tu máquina al arrancar.
- C) Montar un volumen en el puerto 8000, para que el contenedor comparta su conexión con tu máquina.
- D) Publicar el puerto con `-p 8000:8000`, para que tu máquina pueda llegar al del contenedor.

<details><summary>Respuesta</summary>

**D.** El servicio funciona, pero su puerto existe solo dentro del contenedor. `EXPOSE` deja escrito qué puerto usa la imagen y no lo abre. Un volumen comparte archivos, no puertos.

</details>

**5.** Un contenedor corre cada noche con `docker run --rm`. Lee pedidos nuevos y guarda en `/app/estado` hasta cuál llegó, para no repetirlos. No usa volúmenes. ¿Qué pasa la segunda noche?

- A) Continúa desde el último pedido, porque la imagen guarda lo que escribió el contenedor anterior.
- B) Procesa todos los pedidos otra vez, porque cada contenedor empieza con esa carpeta vacía.
- C) Procesa solo los pedidos nuevos, porque `--rm` borra el contenedor y conserva sus archivos.
- D) Falla al arrancar, porque la carpeta del estado quedó bloqueada por el contenedor de la primera noche.

<details><summary>Respuesta</summary>

**B.** La imagen no cambia con lo que hace un contenedor, y `--rm` lo borra con todo lo que escribió. Si el proceso además inserta filas en una base, los pedidos quedan duplicados. Hace falta un volumen con nombre en `/app/estado`.

</details>

**6.** La imagen de un proyecto pesa 6 GB porque incluye los datos con `COPY datos/ datos/`. Los datos se actualizan todos los días. Alguien dice que el único problema es que tarda en descargarse. ¿Qué otro problema trae?

- A) La caché deja de funcionar para las librerías, aunque se instalen antes de copiar los datos.
- B) El contenedor no puede leer los datos, porque los archivos de una imagen están comprimidos.
- C) El contenedor modifica los datos de la imagen al correr, y la siguiente ejecución los encuentra cambiados.
- D) Hay que construir y publicar una imagen cada día, y quien la descargue se lleva también los datos.

<details><summary>Respuesta</summary>

**D.** El código y los datos cambian a ritmos distintos. Con un volumen, la misma imagen procesa los datos de cada día. Además, si los datos tienen información de personas, publicar la imagen es publicarla a ella también.

</details>

## Entrega

Los ejercicios 2 y 3: el `Dockerfile`, el `correr.sh` y la salida de cada `comprobar.sh` en el mensaje del pull request.
