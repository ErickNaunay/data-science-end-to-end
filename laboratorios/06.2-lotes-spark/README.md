# 06.2 Procesamiento por lotes con Spark

> Objetivo: procesar con Spark un volumen que no cabe en una máquina, calcular cuántos workers hacen falta y construir una One Big Table validando cada join.

**Lectura previa:** ["Apache Spark: A Unified Engine for Big Data Processing"](https://cacm.acm.org/research/apache-spark/), Zaharia y otros, Communications of the ACM, 2016. Lee la introducción y "Programming Model".

**Referencia:** [Performance Tuning: caché y particiones desbalanceadas (Spark)](https://spark.apache.org/docs/latest/sql-performance-tuning.html).

## Contexto

pandas trabaja en la memoria de una sola máquina. Spark divide los datos en **particiones** y las reparte entre workers. Cada núcleo procesa una partición a la vez, y eso es una **task**.

También podrías comprar una máquina más grande, o leer el archivo por partes con pandas. Funciona, pero sigue siendo una sola máquina, y algún día no alcanza. Con Spark agregas más máquinas y el código no cambia.

### Driver y executors

| Pieza | Qué hace |
|---|---|
| Driver | Corre tu programa, arma el plan y reparte las tasks |
| Cluster manager | Asigna las máquinas |
| Executor | Un proceso en cada worker que ejecuta las tasks y guarda datos en memoria |

El driver es un solo proceso. `collect()` le envía todas las filas, y con millones se queda sin memoria. Para mirar los datos usa `show(20)`.

### Transformaciones y acciones

`filter`, `withColumn`, `join` y `groupBy` son transformaciones. Spark las anota en un plan, pero todavía no calcula nada. `count`, `show`, `collect` y `write` son acciones. Cuando llamas a una, Spark corre todo el plan, desde que lee los datos.

Si llamas a dos acciones sobre el mismo resultado, Spark lo calcula dos veces. Con `cache()` lo guarda en memoria la primera vez y la segunda ya no lo calcula. Úsalo solo cuando lo necesites, porque ocupa memoria.

### Shuffle

Para sumar las ventas de cada tienda, todas las filas de una tienda tienen que estar en la misma partición. Spark las mueve de un executor a otro, y eso se llama shuffle. Suele ser lo más lento de un job. Si unes una tabla grande con una pequeña, lo puedes evitar: con `broadcast(tabla)`, cada executor recibe una copia de la pequeña y la grande no se mueve. Spark lo hace por su cuenta si sabe que la tabla pesa menos de 10 MB.

### Cuántos archivos se guardan

Spark guarda un archivo por cada partición. Después de un `groupBy` hay 200 particiones, si no cambias ese número, así que un resumen de 900 filas puede quedar en 200 archivos muy pequeños. Con `resumen.coalesce(1)` antes de guardar queda uno solo. Las versiones recientes de Spark juntan solas las particiones pequeñas.

### Cuántos workers

```
oleadas  = tiempo disponible / duración de una task
workers  = particiones / (oleadas × núcleos por worker), redondeado hacia arriba
```

Una oleada es cuando todos los núcleos procesan una partición cada uno, al mismo tiempo. Ejemplo: tienes 200 particiones, cada una tarda 45 segundos, y hay 5 minutos. En 5 minutos caben 6 oleadas. Un worker de 4 núcleos procesa 6 × 4 = 24 particiones. Para 200 necesitas 9 workers.

### Cuando una partición tiene muchas más filas

Si una partición tarda 6 minutos, el job tarda al menos 6 minutos, con 5 workers o con 500, porque una partición la procesa un solo núcleo. Hay que repartir sus filas. Una forma es agregar un número al azar a la clave, para que la tienda más grande quede dividida en varios grupos. Se llama salting. En los joins, Spark 3 divide solo una partición muy grande. En el ejercicio 1 lo tienes que hacer tú.

### Star schema y OBT

Una **One Big Table** junta los hechos y sus dimensiones en una sola tabla ancha.

| | Star schema | OBT |
|---|---|---|
| Para qué | Reportes de distintas áreas | Entrenar un modelo, tableros con una sola tabla |
| Si cambia un cliente | Se actualiza una fila | Hay que reconstruir la tabla |
| Joins al consultar | Sí | No |

Antes de guardar una OBT comprueba que tiene las mismas filas que los hechos, que la clave no se repite y que la suma de una medida no cambió.

## Preparación

Spark corre en modo local, sobre los núcleos de tu Codespace. El código es el mismo que en un clúster.

Mientras un script corre, Spark publica su interfaz web en el puerto **4040**. El script termina en segundos y la interfaz se cierra con él, así que el ejercicio 1 acepta `--ui` para esperar antes de cerrar:

```bash
python3 ejercicio1_ventas.py --ui
```

Abre el puerto 4040 desde la pestaña **Ports** y entra a **Jobs**. Sin el `cache()` del TODO 1, `show` y `write` lanzan sus propios jobs y cada uno vuelve a leer las ventas. Con `cache()`, la pestaña **Storage** muestra lo que quedó en memoria. Presiona Enter en la terminal para terminar. Si no abre, revisa que no haya otra sesión de Spark esperando en otra terminal: termínala con Enter y vuelve a correr el script.

## Ejercicio 1: ventas de una cadena

**Archivo:** [`ejercicio1_ventas.py`](./starter/ejercicio1_ventas.py).

1. Mira cuántas filas se procesan con dos acciones y evita repetir el trabajo (`TODO 1`).
2. Calcula cuántos workers necesita un job (`TODO 2`).
3. Una tienda concentra la mitad de las ventas. Reparte sus filas entre particiones (`TODO 3`).
4. Construye la OBT. Corrige la dimensión que multiplica filas y compara filas, claves y monto (`TODO 4`).
5. Guarda la OBT en Parquet, particionada por mes (`TODO 5`).

## Ejercicio 2: transformaciones, acciones y caché

**Archivo:** [`ejercicio2_medidores.py`](./starter/ejercicio2_medidores.py), con lecturas de medidores de agua.

1. Filtra y calcula la columna sin que las acciones repitan el trabajo.
2. Agrega el consumo por zona.
3. Guarda el resultado en Parquet.
4. Calcula los workers de un job.
5. Decide si agregar workers arregla una partición lenta y reparte las filas.

## Ejercicio 3: OBT con validación de joins

**Archivo:** [`ejercicio3_obt.py`](./starter/ejercicio3_obt.py), con el star schema de la biblioteca de la clase 06.1.

1. Encuentra los socios repetidos y los préstamos sin libro.
2. Deja una fila por socio.
3. Construye la OBT con una fila por préstamo y la columna `devolvio_tarde`.
4. Escribe las tres comprobaciones del join.
5. Guárdala en Parquet, particionada por género.

Los ejercicios 2 y 3 terminan con `OK` o `revisa` por cada paso.

## Preguntas

**1.** Un job de Spark lee 800 millones de clics, los agrupa por país y guarda 40 filas. Funciona bien. Para revisar los datos, alguien agrega `clics.collect()` antes de agrupar, y el job falla por falta de memoria. Los executors tienen memoria libre. ¿Por qué falla?

- A) `collect()` copia todas las filas en cada executor, y ninguno puede guardar 800 millones.
- B) `collect()` envía todas las filas al driver, que es un solo proceso y no tiene memoria para ellas.
- C) `collect()` obliga a leer los datos dos veces, y la segunda lectura no encuentra espacio.
- D) `collect()` ordena las filas antes de mostrarlas, y ordenar necesita más memoria que agrupar.

<details><summary>Respuesta</summary>

**B.** El driver coordina y los executors procesan. Agrupar deja 40 filas y eso cabe en cualquier lado. `collect()` trae todo a un solo lugar. Para mirar unas filas alcanza con `clics.show(20)`.

</details>

**2.** Un job tiene 96 particiones y cada una tarda 1 minuto en un núcleo. Hoy corre con 3 workers de 8 núcleos y tarda 4 minutos. Puedes agregar más workers iguales. ¿Con cuántos workers ya no sirve de nada agregar otro?

- A) Con 6, porque con el doble de workers cada núcleo procesa una sola partición.
- B) Con 96, porque hace falta un worker por cada partición.
- C) Siempre sirve, porque cada worker nuevo le quita trabajo a los demás.
- D) Con 12, porque ya hay un núcleo para cada partición.

<details><summary>Respuesta</summary>

**D.** Cada núcleo procesa una partición a la vez. Con 12 workers hay 96 núcleos y todo termina en 1 minuto. Si agregas otro, no le queda ninguna partición. Con 6 workers hay 48 núcleos y todavía tarda 2 minutos.

</details>

**3.** En la Spark UI, un stage tiene 200 tasks. 199 terminan en 30 segundos y una tarda 25 minutos. El job junta las ventas de cada cliente y les aplica una función de Python que calcula la comisión total. Un solo cliente mayorista tiene el 40% de las filas. ¿Cómo haces que termine antes?

- A) Subo de 200 a 400 particiones, para que las filas del mayorista queden divididas en dos.
- B) Duplico el número de workers, para que más máquinas trabajen en la task que tarda 25 minutos.
- C) Reparto las filas de ese cliente en varios grupos y al final sumo los resultados.
- D) Uso executors con más núcleos, para que esa task corra en varios núcleos al mismo tiempo.

<details><summary>Respuesta</summary>

**C.** Todas las filas de una clave van a la misma partición y esa task usa un solo núcleo. Más máquinas, núcleos o particiones no la dividen, porque la clave sigue siendo una. Hay que cambiar la clave, por ejemplo agregando un número del 1 al 20. Con una suma simple el problema casi no aparece, porque Spark suma por adelantado en cada partición. Una función propia necesita todas las filas juntas.

</details>

**4.** Un job une 500 millones de ventas con una tabla de 300 tiendas. En la Spark UI ves que casi todo el tiempo se va en mover las ventas de una máquina a otra. ¿Cómo haces que tarde menos?

- A) Con `broadcast`: cada executor recibe la tabla de tiendas completa.
- B) Con `orderBy`: las dos tablas se ordenan por tienda antes de unirlas.
- C) Con `collect()`: las ventas van al driver y la unión se hace ahí.
- D) Con `cache()`: las ventas se guardan en memoria antes de unirlas.

<details><summary>Respuesta</summary>

**A.** Mover filas entre máquinas se llama shuffle, y suele ser lo más lento de un job. Copiar 300 filas a cada executor es casi gratis. Spark lo hace solo si sabe que la tabla es pequeña, y aquí hay que pedírselo. Ordenar obliga a mover las ventas otra vez.

</details>

**5.** Un job de Spark agrupa las ventas por producto y las guarda con `resumen.write.parquet("resumen")`. El resumen tiene 900 filas, pero la carpeta queda con 200 archivos muy pequeños. ¿Por qué?

- A) Porque el clúster tiene 200 máquinas, y cada una guardó la parte que le tocó.
- B) Porque Spark guarda un archivo por partición, y al agrupar dejó 200 particiones.
- C) Porque Parquet corta el archivo cada vez que junta cinco filas.
- D) Porque Spark guarda 200 copias, por si una máquina se cae.

<details><summary>Respuesta</summary>

**B.** Al agrupar, Spark reparte los datos en 200 particiones si no le dices otra cosa, sin importar cuántas máquinas haya. Con `resumen.coalesce(1)` antes de guardar queda un solo archivo. Las versiones recientes de Spark juntan solas las particiones pequeñas, así que puedes ver menos de 200.

</details>

**6.** Un job lee 2 TB, calcula un resumen y lo guarda con `resumen.write.parquet(...)`. Tarda 12 minutos. Alguien agrega `resumen.count()` antes de guardar, para ver cuántas filas salen, y ahora tarda 23. ¿Por qué tarda casi el doble?

- A) `count()` cambia el número de particiones, y con más particiones la escritura es más lenta.
- B) `count()` es una acción: calcula todo, y Spark lo vuelve a calcular al guardar.
- C) `count()` obliga a ordenar el resumen, y ordenar 2 TB tarda casi lo mismo que leerlos.
- D) `count()` trae el resumen al driver para contar las filas, y ese envío tarda 11 minutos.

<details><summary>Respuesta</summary>

**B.** Spark no guarda un resultado si no se lo pides. Con `resumen.cache()` antes del `count()`, la escritura usa lo que ya está en memoria. También puedes guardar primero y contar las filas del archivo.

</details>

## Entrega

Los ejercicios 2 y 3. La carpeta `salida/` no se sube: se genera al correr.
