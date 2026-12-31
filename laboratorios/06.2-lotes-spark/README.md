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

**1.** Un job lee `clics`, filtra, agrega por país, llama a `resultado.show()` y después a `resultado.write.parquet(...)`. No usa `cache()`. ¿Cuántas veces lee `clics`?

- A) Una, porque Spark guarda el resultado de la primera acción.
- B) Dos, porque cada acción ejecuta el plan desde la lectura.
- C) Tres, una por cada transformación y otra para escribir.
- D) Ninguna hasta `write`, porque `show` solo mira el plan.

<details><summary>Respuesta</summary>

**B.** Filtrar y agregar no leen nada por sí solos. Con `resultado.cache()` antes de `show`, la segunda acción usa la memoria.

</details>

**2.** Un job tiene 240 particiones y cada task tarda 40 segundos. Cada worker tiene 4 núcleos. ¿Cuántos workers necesita para terminar en 4 minutos?

- A) 6
- B) 15
- C) 60
- D) 10

<details><summary>Respuesta</summary>

**D.** En 4 minutos caben 6 oleadas de 40 segundos. Cada worker procesa 6 × 4 = 24 particiones. 240 / 24 = 10.

</details>

**3.** En ese job, una task tarda 9 minutos porque su partición tiene muchas más filas. ¿Qué lo hace terminar en 4 minutos?

- A) Repartir las filas de esa partición con otra clave.
- B) Subir de 10 a 25 workers con los mismos núcleos.
- C) Usar workers de 16 núcleos en lugar de 4.
- D) Agregar `cache()` antes de la agregación.

<details><summary>Respuesta</summary>

**A.** Esa task corre en un solo núcleo. Más workers o más núcleos dejan a los demás esperando.

</details>

**4.** Una OBT tiene 1 050 000 filas. La tabla de hechos tenía 1 000 000. El job terminó bien. ¿Qué revisas?

- A) Si faltan filas de la tabla de hechos en la OBT.
- B) Si alguna columna de texto quedó con valores nulos.
- C) Si una dimensión tiene claves repetidas.
- D) Si el job usó más particiones que las que tenía.

<details><summary>Respuesta</summary>

**C.** Un `left join` nunca pierde filas de la izquierda, pero las repite si encuentra dos parejas. Los totales de esa tabla están inflados.

</details>

**5.** El equipo de Finanzas hace 30 reportes distintos y el de Datos entrena un modelo con las mismas ventas. ¿Qué usa cada uno?

- A) Los dos una OBT, para evitar mantener dos estructuras.
- B) Los dos los archivos crudos, para no depender de nadie.
- C) Finanzas una OBT por reporte y Datos el star schema con sus joins.
- D) Finanzas un star schema y Datos una OBT construida a partir de él.

<details><summary>Respuesta</summary>

**D.** El star schema mantiene una sola definición de cada dimensión. La OBT se construye desde ahí y deja una fila por observación para entrenar.

</details>

**6.** Una máquina de 64 GB procesa el histórico con pandas en bloques. El histórico crece 20% al mes. ¿Cuál es el argumento más fuerte para pasar a Spark?

- A) pandas no puede leer archivos más grandes que la memoria.
- B) Con Spark se agregan máquinas; con pandas el límite es una sola.
- C) Spark siempre es más rápido que pandas, también con pocos datos.
- D) Spark guarda todo el histórico en la memoria de cada worker.

<details><summary>Respuesta</summary>

**B.** pandas sí puede leer por bloques. Lo que no puede es repartir el trabajo entre máquinas. Con pocos datos, Spark suele ser más lento.

</details>

## Entrega

Los ejercicios 2 y 3. La carpeta `salida/` no se sube: se genera al correr.
