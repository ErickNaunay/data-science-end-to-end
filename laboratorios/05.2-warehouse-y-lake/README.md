# 05.2 OLAP: data warehouse y data lake

> Objetivo: llevar datos crudos de un lake a una tabla confiable de un warehouse y elegir dónde guardar cada conjunto según cómo se va a usar.

**Lectura previa:** ["Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics"](https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf), Armbrust, Ghodsi, Xin y Zaharia, CIDR 2021. Lee las secciones 1 y 2.

**Referencias:**

- [Why DuckDB](https://duckdb.org/why_duckdb)
- [Snowflake Connector for Python](https://docs.snowflake.com/en/developer-guide/python-connector/python-connector)

## Contexto

| | OLTP | Data warehouse | Data lake |
|---|---|---|---|
| Ejemplo | PostgreSQL | Snowflake, BigQuery | S3, carpetas de archivos |
| Qué guarda | El estado actual de la operación | Tablas limpias y con esquema | Archivos crudos, de cualquier formato |
| Consulta típica | Una fila: el saldo de un cliente | Muchas filas y pocas columnas | Exploración, entrenamiento |
| Esquema | Al escribir | Al escribir | Al leer |

Lo común es usar los dos últimos juntos. El lake conserva los datos como llegaron y el warehouse guarda lo que se consulta todos los días.

### Lakehouse

Tener los dos obliga a copiar datos, y las copias se atrasan. Un lakehouse agrega transacciones, esquema e historial de versiones a los archivos del lake, con formatos abiertos como Delta Lake o Apache Iceberg. El mismo archivo sirve para un reporte y para entrenar un modelo. Snowflake, BigQuery y Databricks leen Iceberg.

### Datos crudos

Si hoy extraes tres columnas de cada archivo y borras el original, mañana no puedes construir la cuarta. Guarda el crudo. Transformarlo otra vez es barato y recuperarlo no se puede.

### Almacenamiento por columnas

Una base de filas guarda juntas todas las columnas de un registro. Un formato por columnas, como Parquet, guarda juntos todos los valores de cada columna. Para sumar una columna entre 80, lee solo esa. Para traer un registro completo, conviene la base de filas.

### ELT

Primero cargas (`Raw`) y después transformas dentro del warehouse. Si una regla estaba mal, la corriges y vuelves a transformar sin pedir los datos otra vez.

## Preparación

Los scripts usan DuckDB, un warehouse que corre dentro de Python y no necesita cuenta. Las consultas son casi las mismas en Snowflake.

## Ejercicio 1: pedidos de una tienda

**Archivo:** [`ejercicio1_pedidos.py`](./starter/ejercicio1_pedidos.py). Los pedidos crudos están en `lago/pedidos/`, una carpeta por fecha.

1. Convierte la lista de productos de cada pedido en filas (`TODO 1`).
2. Mira el precio promedio por canal. La web envía centavos: corrige la unidad (`TODO 2`).
3. Calcula el monto por ciudad sin perder ventas de clientes que no están en el catálogo (`TODO 3`).
4. Compara la misma consulta en CSV y en Parquet (`TODO 4`). Mira qué pasa cuando lee todas las columnas.
5. Decide dónde guardarías tres conjuntos de datos (`TODO 5`).

### Snowflake

El PSet 2 usa Snowflake. Con [`cargar_snowflake.py`](./starter/cargar_snowflake.py) subes la tabla `ventas` del ejercicio 1:

1. Crea una cuenta de prueba en [signup.snowflake.com](https://signup.snowflake.com/).
2. Copia `.env.example` como `.env` y complétalo. El identificador de la cuenta tiene la forma `organizacion-cuenta`.
3. Después del ejercicio 1, desde `starter/`, carga `.env` y corre el script. El conector ya está en `requirements.txt`:

   ```
   set -a; source .env; set +a
   python3 cargar_snowflake.py
   ```

   Si la cuenta pide doble factor (MFA), pasa el código de tu app al correr: `SNOWFLAKE_PASSCODE=123456 python3 cargar_snowflake.py`. Para lo que corre sin ti, como Kestra o dbt en el PSet 2, usa un [token de acceso programático](https://docs.snowflake.com/en/user-guide/programmatic-access-tokens) en lugar de la contraseña.

4. Busca la tabla en `CURSO.RAW.VENTAS`.

El warehouse de Snowflake es la máquina que ejecuta las consultas y cobra por el tiempo que está encendida. El script lo crea del tamaño más pequeño y lo suspende después de 60 segundos sin uso.

## Ejercicio 2: del JSON crudo a una tabla

**Archivo:** [`ejercicio2_reservas.py`](./starter/ejercicio2_reservas.py), con reservas de hoteles.

1. Crea una tabla con una fila por noche.
2. Lleva todas las tarifas a dólares. La agencia envía centavos.
3. Compara la tarifa promedio de cada origen. Si la unidad quedó bien, se parecen.
4. Calcula las noches y el monto por ciudad, sin perder las de hoteles que no están en el catálogo.
5. Cuenta cuántas noches habría perdido un `JOIN` común.

## Ejercicio 3: consultas por columnas y almacenamiento

**Archivo:** [`ejercicio3_consultas.py`](./starter/ejercicio3_consultas.py), con un millón de lecturas de plantas eléctricas.

1. Convierte el CSV a Parquet, sin perder filas.
2. Compara el tamaño de los dos archivos.
3. Mide el consumo por planta en los dos formatos.
4. Mide en Parquet una consulta que lee todas las columnas.
5. Elige dónde guardar cinco conjuntos de datos.

Los ejercicios 2 y 3 terminan con `OK` o `revisa` por cada paso.

## Preguntas

**1.** Un equipo guarda grabaciones de llamadas en audio. Todavía no sabe qué modelos va a construir. Pesan 3 TB al mes. ¿Dónde conviene?

- A) En el warehouse, para que todos los datos queden en un solo sistema.
- B) En el lake, sin transformar, porque no se sabe qué se va a extraer.
- C) En PostgreSQL, con una fila por llamada y el audio en una columna.
- D) En ninguno: basta con guardar la duración y el motivo de cada llamada.

<details><summary>Respuesta</summary>

**B.** El lake acepta cualquier formato y cuesta poco por TB. Guardar solo la duración y el motivo cierra la puerta a todo lo demás.

</details>

**2.** Una tabla tiene 120 columnas y 400 millones de filas. Un reporte suma `ventas` por `mes`. ¿Qué la hace rápida en un warehouse?

- A) Tiene un índice en cada una de las 120 columnas.
- B) Guarda juntas todas las columnas de cada registro.
- C) Lee solo las dos columnas que la consulta necesita.
- D) Carga la tabla completa en memoria antes de sumar.

<details><summary>Respuesta</summary>

**C.** Es la ventaja del almacenamiento por columnas. Si la consulta pidiera las 120, casi toda la ventaja desaparece.

</details>

**3.** Después de un `JOIN` entre ventas y clientes, el total baja 3%. Nadie cambió las ventas. ¿Cuál es la causa más probable?

- A) Hay ventas de clientes que no están en la tabla de clientes.
- B) El `JOIN` redondea los montos de cada venta antes de sumarlos.
- C) El `JOIN` duplicó las ventas de los clientes que compran más.
- D) La tabla de clientes tiene más columnas que la de ventas.

<details><summary>Respuesta</summary>

**A.** `JOIN` descarta lo que no encuentra pareja, sin avisar. Duplicar filas subiría el total. Con `LEFT JOIN` se ven las ventas sin cliente.

</details>

**4.** Un pipeline limpia los datos antes de cargarlos y no guarda el original. Un mes después, el equipo descubre que la regla de limpieza borraba devoluciones. ¿Qué habría evitado la pérdida?

- A) Correr la limpieza dos veces y comparar los resultados.
- B) Cargar primero los datos crudos y transformarlos después.
- C) Guardar el resultado limpio en Parquet en lugar de CSV.
- D) Usar un warehouse más grande para la transformación.

<details><summary>Respuesta</summary>

**B.** Con los datos crudos se corrige la regla y se transforma otra vez. Sin ellos, hay que pedirle a la fuente un mes que quizá ya no tiene.

</details>

**5.** El precio promedio de un canal es 100 veces mayor que el de los otros. ¿Qué revisas primero?

- A) Si ese canal vende productos más caros que los demás.
- B) Si la tabla tiene filas duplicadas en ese canal.
- C) Si faltan ventas de ese canal en el warehouse.
- D) Si ese canal envía el precio en centavos.

<details><summary>Respuesta</summary>

**D.** Un factor exacto de 100 o 1000 casi siempre es un cambio de unidad. Unas filas duplicadas no multiplican el promedio por 100.

</details>

**6.** Una app muestra el saldo de una cuenta y lo actualiza con cada compra. Hoy usa un warehouse y tarda 2 segundos. ¿Qué conviene?

- A) Usar una base de filas, como PostgreSQL, para ese saldo.
- B) Agregar columnas a la tabla para que la consulta lea menos filas.
- C) Pasar los saldos al lake, que responde más rápido con pocos datos.
- D) Encender un warehouse más grande durante el horario de compras.

<details><summary>Respuesta</summary>

**A.** La consulta trae y cambia un solo registro. El warehouse está hecho para recorrer muchas filas y sumar.

</details>

## Entrega

Los ejercicios 2 y 3. Los archivos `.duckdb`, `lecturas.csv` y `lecturas.parquet` no se suben: se generan al correr.
