# 06.2 Procesamiento por lotes con Spark

> Objetivo: procesar con Spark un volumen que no cabe en una máquina, calcular cuántos workers hacen falta y construir una One Big Table validando cada join.

**Lectura previa:** ["Apache Spark: A Unified Engine for Big Data Processing"](https://cacm.acm.org/research/apache-spark/), Zaharia y otros, Communications of the ACM, 2016. Lee la introducción y "Programming Model".

**Referencia:** [Performance Tuning: caché y particiones desbalanceadas (Spark)](https://spark.apache.org/docs/latest/sql-performance-tuning.html).

## Contexto

pandas trabaja en la memoria de una sola máquina. Spark divide los datos en **particiones** y las reparte entre workers. Cada núcleo procesa una partición a la vez, y eso es una **task**.

### Transformaciones y acciones

`filter`, `withColumn`, `join` y `groupBy` son transformaciones: solo declaran qué hacer. `count`, `show`, `collect` y `write` son acciones: ejecutan el plan completo, desde la lectura.

Dos acciones sobre el mismo resultado repiten el trabajo. `cache()` lo guarda en memoria después de la primera. No conviene en todo, porque ocupa memoria.

### Cuántos workers

```
oleadas  = tiempo disponible / duración de una task
workers  = particiones / (oleadas × núcleos por worker), redondeado hacia arriba
```

Con 200 particiones de 45 segundos, 5 minutos y 4 núcleos por worker: 6 oleadas, 24 tasks por worker, 9 workers.

### Particiones desbalanceadas

Si una partición tarda 6 minutos, el job tarda al menos 6 minutos, con 5 workers o con 500. Una partición no se divide entre núcleos. Hay que repartir los datos de otra forma, por ejemplo con una columna adicional en la clave (salting). En los joins, Spark 3 divide por su cuenta una partición muy grande. En una agregación como la del ejercicio 1, no.

### Star schema y OBT

Una **One Big Table** junta los hechos y sus dimensiones en una sola tabla ancha.

| | Star schema | OBT |
|---|---|---|
| Para qué | Reportes de distintas áreas | Entrenar un modelo, tableros con una sola tabla |
| Si cambia un cliente | Se actualiza una fila | Hay que reconstruir la tabla |
| Joins al consultar | Sí | No |

Antes de guardar una OBT comprueba que tiene las mismas filas que los hechos, que la clave no se repite y que la suma de una medida no cambió.

### Driver y executors

| Pieza | Qué hace |
|---|---|
| Driver | Corre tu programa, arma el plan y reparte las tasks |
| Cluster manager | Asigna las máquinas |
| Executor | Un proceso en cada worker que ejecuta las tasks y guarda datos en memoria |

El driver es un solo proceso. `collect()` le envía todas las filas, y con millones se queda sin memoria. Para mirar los datos usa `show(20)`.

### Shuffle

Para agrupar o unir, las filas con la misma clave tienen que estar en la misma partición. Moverlas entre executors se llama shuffle, y suele ser lo más caro de un job. En un join con una tabla pequeña se puede evitar: con `broadcast(tabla)`, cada executor recibe una copia completa y la tabla grande no se mueve. Spark lo hace solo cuando sabe que la tabla pesa menos de 10 MB.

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

- A) `collect()` obliga a leer los datos dos veces, y la segunda lectura no encuentra espacio.
- B) `collect()` copia todas las filas en cada executor, y ninguno puede guardar 800 millones.
- C) `collect()` ordena las filas antes de mostrarlas, y ordenar necesita más memoria que agrupar.
- D) `collect()` envía todas las filas al driver, que es un solo proceso y no tiene memoria para ellas.

<details><summary>Respuesta</summary>

**D.** El driver coordina y los executors procesan. Agrupar deja 40 filas y eso cabe en cualquier lado. `collect()` trae todo a un solo lugar. Para mirar unas filas alcanza con `clics.show(20)`.

</details>

**2.** Un job tiene 96 particiones y cada task tarda 1 minuto. El clúster tiene 3 workers de 8 núcleos y tarda 4 minutos. Se puede agregar workers iguales. ¿Desde qué cantidad deja de bajar el tiempo?

- A) No deja de bajar, porque cada worker nuevo toma una parte de las tasks que quedan.
- B) Desde 96 workers, porque hace falta un worker por cada partición.
- C) Desde 12 workers, porque ya hay un núcleo por partición y el job tarda 1 minuto.
- D) Desde 6 workers, porque al duplicar el clúster cada núcleo ya procesa una sola partición.

<details><summary>Respuesta</summary>

**C.** Una partición la procesa un núcleo. Con 24 núcleos hay 4 vueltas de 1 minuto. Con 12 workers hay 96 núcleos y una sola vuelta. Los que agregues después no reciben trabajo. Con 6 workers son 48 núcleos y todavía hacen falta 2 minutos.

</details>

**3.** En la Spark UI, un stage tiene 200 tasks. 199 terminan en 30 segundos y una tarda 25 minutos. El job junta las ventas de cada cliente y les aplica una función de Python que calcula la comisión total. Un solo cliente mayorista tiene el 40% de las filas. ¿Qué cambio ayuda?

- A) Usar executors con más núcleos, para que esa task corra en varios núcleos al mismo tiempo.
- B) Repartir las filas de ese cliente en varios grupos, calcular cada uno y sumar los resultados.
- C) Duplicar el número de workers, para que más máquinas trabajen en la task que tarda 25 minutos.
- D) Subir de 200 a 400 particiones, para que las filas del mayorista queden divididas en dos.

<details><summary>Respuesta</summary>

**B.** Todas las filas de una clave van a la misma partición y esa task usa un solo núcleo. Más máquinas, núcleos o particiones no la dividen, porque la clave sigue siendo una. Hay que cambiar la clave, por ejemplo agregando un número del 1 al 20. Con una suma simple el problema casi no aparece, porque Spark suma por adelantado en cada partición. Una función propia necesita todas las filas juntas.

</details>

**4.** Un job une 500 millones de ventas con una tabla de 300 tiendas. La Spark UI muestra que la mayor parte del tiempo se va en mover las ventas entre máquinas. ¿Qué cambio reduce ese tiempo?

- A) Enviar la tabla de tiendas completa a cada executor con `broadcast`, para que las ventas no se muevan.
- B) Enviar las ventas al driver y hacer la unión ahí, porque la tabla de tiendas es muy pequeña.
- C) Ordenar las dos tablas por tienda antes de unirlas, para que cada executor encuentre su pareja.
- D) Guardar las ventas con `cache()` antes de la unión, para que el movimiento se haga desde la memoria.

<details><summary>Respuesta</summary>

**A.** Mover filas entre máquinas es un shuffle, el paso más caro del job. Copiar 300 filas a cada executor cuesta casi nada. Spark lo hace solo cuando sabe que una tabla es pequeña, y aquí hay que pedírselo. Ordenar las dos tablas es justo lo que obliga a mover las ventas.

</details>

**5.** Una tabla de ventas tiene 1 000 000 de filas. Un job la une por la izquierda con productos, tiendas y clientes para armar una sola tabla ancha (OBT). La OBT queda con 1 050 000 filas y el job termina sin errores. ¿Qué pasó?

- A) Algunas ventas llegaron mientras corría el job, y la OBT las incluyó.
- B) Algunas ventas no encontraron pareja, y Spark agregó una fila con vacíos por cada una.
- C) Algunas particiones se procesaron dos veces, porque un executor se reinició.
- D) Alguna de las tres tablas tiene claves repetidas, y sus ventas aparecen más de una vez.

<details><summary>Respuesta</summary>

**D.** Un `left join` conserva todas las ventas, con pareja o sin ella. Solo suma filas cuando encuentra dos parejas. Los totales de la OBT están inflados. Se revisa contando las claves repetidas en cada tabla antes de unir.

</details>

**6.** Un job lee 2 TB, calcula un resumen y lo guarda con `resumen.write.parquet(...)`. Tarda 12 minutos. Alguien agrega `resumen.count()` antes de guardar, para ver cuántas filas salen, y ahora tarda 23. ¿Qué explica los 11 minutos?

- A) `count()` obliga a ordenar el resumen, y ordenar 2 TB tarda casi lo mismo que leerlos.
- B) `count()` es una acción: calcula todo, y Spark lo vuelve a calcular al guardar.
- C) `count()` cambia el número de particiones, y con más particiones la escritura es más lenta.
- D) `count()` trae el resumen al driver para contar las filas, y ese envío tarda 11 minutos.

<details><summary>Respuesta</summary>

**B.** Spark no guarda un resultado si no se lo pides. Con `resumen.cache()` antes del `count()`, la escritura usa lo que ya está en memoria. También puedes guardar primero y contar las filas del archivo.

</details>

## Entrega

Los ejercicios 2 y 3. La carpeta `salida/` no se sube: se genera al correr.
