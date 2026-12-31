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

Muchas empresas usan un lake y también un warehouse. En el lake guardan los datos como llegaron, y en el warehouse, las tablas que se consultan todos los días.

### Lakehouse

Si tienes los dos, copias datos de uno al otro, y las copias se atrasan. Un lakehouse guarda los datos una sola vez, en los archivos del lake, y les agrega lo que tiene un warehouse: un esquema, transacciones y un historial de versiones. Usa formatos abiertos como Delta Lake o Apache Iceberg. Así, el mismo archivo sirve para un reporte y para entrenar un modelo.

### Datos crudos

Si hoy sacas tres columnas de cada archivo y borras el original, mañana no puedes sacar la cuarta. Guarda siempre el archivo original: transformarlo otra vez es barato, pero si lo borras ya no lo recuperas.

### Almacenamiento por columnas

Una base como PostgreSQL guarda los datos por filas: todos los campos de un cliente están juntos. Parquet los guarda por columnas: todos los montos están juntos. Si una tabla tiene 80 columnas y quieres sumar una, Parquet lee solo esa. Si quieres ver todos los datos de un cliente, conviene la base por filas.

### ELT

ELT significa extraer, cargar y transformar, en ese orden. Primero cargas los datos como llegaron, en `Raw`, y después los transformas dentro del warehouse. Si una regla estaba mal, la corriges y transformas otra vez, sin volver a pedir los datos.

### Particiones en el lake

Particionar es guardar los archivos en carpetas según una columna, por ejemplo una por día: `ventas/fecha=2026-03-01/`. Si preguntas por un día, solo se abre esa carpeta. Elige una columna por la que casi siempre filtras y que no tenga demasiados valores. Si particionas por cliente y tienes millones, quedan millones de archivos muy pequeños, y abrirlos tarda más que leerlos.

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

**1.** Un equipo recibe 3 TB de grabaciones de llamadas al mes. Hoy solo usa la duración y el motivo de cada llamada. El próximo año quiere entrenar modelos con el audio, pero todavía no sabe cuáles. ¿Dónde guarda cada cosa?

- A) El audio en el data lake, y la duración y el motivo en una tabla del warehouse.
- B) Todo en el data lake, porque el warehouse no guarda duraciones ni textos.
- C) El audio, la duración y el motivo en el warehouse, para tener todo en un solo lugar.
- D) La duración y el motivo en el warehouse. El audio se borra para no pagar por 3 TB al mes.

<details><summary>Respuesta</summary>

**A.** El data lake acepta cualquier tipo de archivo y es barato. El warehouse responde rápido las preguntas que se repiten. Si borras el audio ahorras hoy, pero el próximo año no hay con qué entrenar.

</details>

**2.** Una tabla de ventas tiene 120 columnas y 400 millones de filas. Un reporte suma el monto por mes. En una base que guarda los datos por filas tarda 6 minutos. En un warehouse, que los guarda por columnas, tarda 4 segundos. ¿Por qué hay tanta diferencia?

- A) Porque el warehouse tiene un índice en cada columna y encuentra más rápido cada mes.
- B) Porque el warehouse borra las ventas repetidas y tiene menos filas que sumar.
- C) Porque el warehouse lee solo las dos columnas que necesita, y la otra base lee las 120.
- D) Porque el warehouse guarda toda la tabla en memoria y responde desde ahí.

<details><summary>Respuesta</summary>

**C.** La base por filas tiene que pasar por las 120 columnas de cada venta para usar dos. Si el reporte pidiera todas las columnas, casi no habría diferencia.

</details>

**3.** Un reporte suma las ventas del mes: 1 000 000 de dólares. Alguien agrega un `JOIN` con la tabla de clientes para mostrar la ciudad, y el total baja a 970 000. Nadie cambió las ventas. ¿Qué pasó?

- A) Hay ventas de clientes que no están en la tabla de clientes, y el `JOIN` las descarta.
- B) Hay clientes repetidos en la tabla de clientes, y el `JOIN` elimina sus ventas duplicadas.
- C) Hay clientes con la ciudad vacía, y el `JOIN` descarta sus ventas al no poder mostrarla.
- D) Hay ventas del último día sin confirmar, y el `JOIN` las excluye hasta que se confirmen.

<details><summary>Respuesta</summary>

**A.** `JOIN` conserva solo las filas que encuentran pareja y no avisa. Los clientes repetidos harían subir el total. Una ciudad vacía no elimina la fila. Con `LEFT JOIN` aparecen las ventas sin cliente.

</details>

**4.** Un data lake guarda las ventas en Parquet, en carpetas por fecha: `ventas/fecha=2026-03-01/`. Todas las consultas filtran por fecha. Alguien propone dividir además por `cliente_id`, que tiene 2 millones de valores. ¿Qué va a pasar?

- A) Las consultas por fecha van a tardar lo mismo, porque el motor ignora la segunda división.
- B) Se crean millones de archivos muy pequeños, y listarlos y abrirlos va a tardar más que leer las ventas.
- C) Los archivos van a ocupar menos espacio, porque las ventas de un cliente se parecen entre sí.
- D) Las consultas por fecha van a ser más rápidas, porque cada archivo contiene menos filas que antes.

<details><summary>Respuesta</summary>

**B.** Dividir ayuda cuando la columna tiene pocos valores y se usa en los filtros. Con 2 millones de clientes, cada día queda partido en miles de archivos. Para buscar por cliente alcanza con ordenar las filas dentro de cada fecha.

</details>

**5.** Un proceso limpia las ventas antes de guardarlas y no conserva los datos originales. Un mes después, el equipo descubre que la limpieza borraba las devoluciones. La fuente solo guarda los últimos 7 días, así que ese mes ya no se puede recuperar. ¿Cómo evitas que vuelva a pasar?

- A) Pidiendo a la fuente que guarde 30 días en lugar de 7.
- B) Probando la limpieza con un día de datos antes de correrla con todo el mes.
- C) Guardando los datos limpios en Parquet, que conserva los tipos y las fechas.
- D) Guardando primero los datos como llegan, y limpiándolos después en otra tabla.

<details><summary>Respuesta</summary>

**D.** Si tienes los datos originales, corriges la regla y vuelves a limpiar. Probar con un día ayuda, pero no te salva de un error que nadie nota. Los 30 días dependen de otro equipo, y el problema se repite en el día 31.

</details>

**6.** Una app de un banco muestra el saldo de cada cliente y lo cambia con cada compra. Hoy lee el saldo de un warehouse y tarda 2 segundos. El banco también quiere un reporte diario de compras por ciudad. ¿Dónde guarda cada cosa?

- A) Todo en el warehouse, con más máquinas en las horas de mayor uso.
- B) El saldo en una base como PostgreSQL, y una copia de las compras en el warehouse.
- C) El saldo en el data lake, porque responde rápido cuando la consulta pide pocos datos.
- D) Todo en PostgreSQL, porque el reporte usa los mismos datos que la app.

<details><summary>Respuesta</summary>

**B.** PostgreSQL está hecho para leer y cambiar una fila a la vez. El warehouse está hecho para sumar millones. Si el reporte corre en la misma base que la app, los clientes sienten la demora al pagar.

</details>

## Entrega

Los ejercicios 2 y 3. Los archivos `.duckdb`, `lecturas.csv` y `lecturas.parquet` no se suben: se generan al correr.
