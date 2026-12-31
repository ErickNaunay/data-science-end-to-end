# 07.2 Laboratorio Integrador I

> Objetivo: dejar corriendo una cadena de datos de principio a fin, desde la fuente hasta una OBT, detectar una falla y recuperar las fechas perdidas.

No hay lectura nueva. Ten a mano los laboratorios de las clases 03.2 a 07.1.

## Contexto

La cadena es la misma del PSet 2, con datos comunes y DuckDB en lugar de Snowflake:

```
fuente → extraer.py → lago/ → cargar.py → raw → dbt (Bronze, Silver, Gold) → obt.py → salida/obt
```

| Etapa | Qué puede fallar | Cómo se controla | Clase |
|---|---|---|---|
| Extraer | La fuente responde 503 | Reintentos con espera creciente | 04.2 |
| Lake | Alguien transforma antes de guardar | Se guarda como llegó | 05.2 |
| Cargar | La fecha se carga dos veces | Se reemplaza la fecha completa | 04.2 |
| Cargar | La fuente cambia sin avisar | Contrato de datos | 05.1 |
| dbt | Un join multiplica filas | Grano, `unique` y `relationships` | 06.1 |
| OBT | Se pierden o repiten observaciones | Comparar filas y claves antes de guardar | 06.2 |

`pipeline.py` corre las etapas en orden para las fechas que le pases. Hace en tu terminal lo que hace un flow de Kestra: reintenta la extracción cuando falla la red, se detiene si una etapa falla y recibe la fecha como parámetro. Para que corra sola cada noche, se empaqueta en una imagen (03.2) y se llama desde un flow con la fecha de la ejecución (04.2).

## Ejercicio 1: ventas de una tienda

**Carpeta:** [`starter/tienda/`](./starter/tienda/). La cadena está armada y se detiene en las pruebas de dbt.

```
cd laboratorios/07.2-integrador-datos/starter/tienda
python3 pipeline.py 2026-05-01 2026-05-02 2026-05-03
```

1. Corre la cadena dos veces con las mismas fechas y cuenta las filas de `raw.ventas`. Corrige la carga (`TODO 1`, en `cargar.py`).
2. Lee qué pruebas fallaron. Quita los reenvíos (`TODO 2`, en `int_ventas.sql`).
3. Deja un cliente por fila (`TODO 3`, en `dim_cliente.sql`).
4. Corre la cadena completa y compara las filas de `fct_ventas` y de la OBT.
5. Cambia el promedio del contrato para que una fecha no cumpla. Mira dónde se detiene y qué quedó en la base. Vuelve al valor original y corre esa fecha otra vez.

## Ejercicio 2: de la fuente a Gold

**Carpeta:** [`starter/bicicletas/`](./starter/bicicletas/). Viajes de un sistema de bicicletas públicas. Usa las fechas del 1 al 3 de mayo de 2026.

1. Guarda en el lake los viajes de cada fecha, sin transformar (`TODO 1`, en `extraer.py`).
2. Carga cada fecha de forma que se pueda repetir (`TODO 2`, en `cargar.py`).
3. Escribe el modelo Bronze (`TODO 3`).
4. Escribe el modelo Silver, sin reenvíos y con la duración en minutos (`TODO 4`).
5. Construye la dimensión, los hechos y sus pruebas (`TODO 5`).

Corre `python3 pipeline.py 2026-05-01 2026-05-02 2026-05-03` dos veces y comprueba con `python3 comprobar.py 2`.

## Ejercicio 3: OBT, falla y recuperación

En la misma carpeta, a partir de lo que dejaste en el ejercicio 2.

6. Agrega el contrato en `cargar.py` (`TODO 6`). Corre el 4 de mayo. La cadena se debe detener antes de tocar la base.
7. Construye la OBT con el barrio de origen y de destino (`TODO 7`, en `obt.py`).
8. El proveedor publicó la versión corregida del 4 de mayo. Recupera esa fecha con `python3 pipeline.py --version 2 2026-05-04` y después corre el 5 y el 6.
9. Comprueba que el 4 de mayo tiene duraciones razonables y que ninguna fecha está repetida.

Comprueba con `python3 comprobar.py 3`.

## Preguntas

**1.** Un pipeline tiene cinco etapas: extraer, cargar, transformar, unir y publicar el tablero. Anoche falló la carga. Las tres etapas siguientes corrieron con los datos de ayer, y el tablero se publicó a la hora de siempre. ¿Qué es lo más grave?

- A) Que el tablero muestra datos de ayer como si fueran de hoy, y nadie sabe que debe dudar.
- B) Que tres etapas gastaron tiempo y dinero procesando datos que ya estaban procesados.
- C) Que el tablero se publicó, porque habría sido mejor borrar los datos anteriores antes de empezar.
- D) Que la carga no tenía reintentos, porque con ellos el tablero habría mostrado los datos de hoy.

<details><summary>Respuesta</summary>

**A.** Un tablero caído se nota y uno desactualizado no. Cada etapa debe correr solo si la anterior terminó bien, y el tablero debe mostrar la fecha de sus datos. Los reintentos ayudan solo si el error era pasajero.

</details>

**2.** El contrato rechazó el lote del martes por una columna con la unidad equivocada. El miércoles, la fuente corrigió el error y la carga funcionó. El viernes, alguien suma las ventas de la semana. ¿Qué va a encontrar?

- A) Que el martes tiene solo las filas correctas, porque el contrato rechaza las que tienen el error.
- B) Que falta el martes, hasta que alguien pida ese lote corregido y lo cargue con su fecha.
- C) Que el martes tiene las ventas del lunes, porque la tabla conserva el último lote válido.
- D) Que el martes está incluido en el miércoles, porque la fuente envía lo que quedó pendiente.

<details><summary>Respuesta</summary>

**B.** El contrato hizo su trabajo: evitó datos malos y dejó un hueco. Recuperarlo es un paso aparte. Conviene una alerta que lo recuerde y una consulta que cuente los días cargados.

</details>

**3.** El pipeline guarda los archivos JSON que envía la fuente y las tablas ya transformadas. Para ahorrar 40 dólares al mes, alguien propone borrar los JSON. La fuente conserva una semana. ¿Qué riesgo asume el equipo?

- A) Que las pruebas de dbt dejen de correr, porque leen los archivos JSON cada noche.
- B) Que el orquestador no pueda hacer backfills de la última semana, porque necesita los JSON guardados.
- C) Que el tablero deje de abrir, porque sus gráficos consultan los archivos originales.
- D) Que si una transformación estaba mal, no podrá corregir los datos de más de una semana.

<details><summary>Respuesta</summary>

**D.** Las tablas ya pasaron por las reglas de hoy. Si una borraba filas por error, esas filas solo existen en los JSON. La última semana todavía se puede pedir a la fuente. El equipo tiene que decidir si 40 dólares valen ese riesgo.

</details>

**4.** Anoche fallaron cuatro etapas de cuatro pipelines distintos. ¿En cuál tiene sentido configurar cinco reintentos con espera creciente?

- A) La carga, porque una columna llegó con un valor que no cumple el contrato.
- B) La transformación, porque la prueba `unique` encontró identificadores repetidos.
- C) La extracción, porque la API respondió que el servicio no estaba disponible.
- D) La tabla final, porque tiene más filas que la tabla de ventas de la que sale.

<details><summary>Respuesta</summary>

**C.** Un servicio caído puede volver en unos minutos. Las otras tres fallas están en los datos o en el código: al repetirlas, el resultado es el mismo.

</details>

**5.** Una tabla de viajes tiene 10 000 filas, cada una con un `viaje_id` distinto. Después de unirla con zonas y tarifas, la tabla final también tiene 10 000 filas, pero solo 9950 `viaje_id` distintos. ¿Qué pasó?

- A) Un join perdió 50 viajes y otro repitió filas en la misma cantidad, así que el total no lo muestra.
- B) El join perdió 50 viajes y agregó 50 filas vacías para mantener el total.
- C) La tabla de viajes tenía 50 identificadores repetidos, y el join los hizo visibles.
- D) El join está bien: el número de filas es igual, y la diferencia se debe a viajes con la zona vacía.

<details><summary>Respuesta</summary>

**A.** Contar filas no alcanza, porque una pérdida y una repetición se compensan. Por eso se cuentan también las claves distintas antes y después. La tabla de viajes no puede ser la causa: tenía 10 000 identificadores distintos.

</details>

**6.** La fuente empezó a enviar la duración de los viajes en minutos. Antes la enviaba en segundos. El tipo de dato es el mismo y no hay vacíos. El equipo puede poner un control en cualquier etapa. ¿Dónde conviene?

- A) En el tablero, con una nota que pida avisar si un viaje parece demasiado corto.
- B) En la tabla final, con una prueba que compare el número de filas con la tabla de viajes.
- C) En la transformación, con una prueba `not_null` sobre la duración de cada viaje.
- D) En la carga, con un rango esperado para la duración promedio de los viajes.

<details><summary>Respuesta</summary>

**D.** Mientras más tarde se detecta, más tablas hay que corregir. El número de filas no cambió y no hay vacíos, así que esas dos pruebas pasan sin avisar.

</details>

## Entrega

La carpeta `bicicletas/` con los siete `TODO` resueltos y la salida de `comprobar.py 2` y `comprobar.py 3` en el mensaje del pull request. Las carpetas `lago/` y `salida/` y el archivo `.duckdb` no se suben. Hoy vence el [PSet 2](../../psets/pset-02/README.md).
