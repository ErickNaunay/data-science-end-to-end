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

### Particiones en el lake

Los archivos se guardan en carpetas según una columna, por ejemplo `ventas/fecha=2026-03-01/`. Si la consulta pide un día, el motor abre solo esa carpeta. Conviene una columna con pocos valores que casi siempre esté en el filtro. Con una columna de millones de valores, como el cliente, quedan millones de archivos diminutos y abrirlos cuesta más que leerlos.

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

**1.** Un equipo recibe 3 TB de grabaciones de llamadas al mes. Hoy solo necesita la duración y el motivo de cada llamada, pero quiere entrenar modelos con el audio el próximo año. No sabe cuáles. ¿Qué diseño conviene?

- A) El audio y las dos columnas en el data lake, porque el warehouse no guarda duraciones ni textos.
- B) La duración y el motivo en el warehouse, y borrar el audio para no pagar por 3 TB al mes.
- C) El audio en el data lake, como llega, y la duración y el motivo en una tabla del warehouse.
- D) El audio y las dos columnas en el warehouse, para consultar todo desde un solo sistema.

<details><summary>Respuesta</summary>

**C.** El lake acepta cualquier formato y cuesta poco por TB. El warehouse responde rápido las preguntas que se repiten. Borrar el audio ahorra hoy y elimina los modelos del próximo año: esos datos no se recuperan.

</details>

**2.** Una tabla de ventas tiene 120 columnas y 400 millones de filas. Un reporte suma el monto por mes. En una base que guarda por filas tarda 6 minutos y en un warehouse tarda 4 segundos. ¿Qué explica la mayor parte de la diferencia?

- A) El warehouse guarda cada columna junta y lee solo las dos que el reporte necesita.
- B) El warehouse tiene un índice por cada columna y encuentra más rápido las filas de cada mes.
- C) El warehouse carga la tabla completa en memoria la primera vez y después responde desde ahí.
- D) El warehouse guarda menos filas, porque elimina las ventas que se repiten al cargarlas.

<details><summary>Respuesta</summary>

**A.** La base por filas lee las 120 columnas de cada venta para usar dos. Si el reporte pidiera las 120, casi toda la ventaja desaparecería.

</details>

**3.** Un reporte suma las ventas del mes: 1 000 000 de dólares. Alguien agrega un `JOIN` con la tabla de clientes para mostrar la ciudad, y el total baja a 970 000. Nadie cambió las ventas. ¿Qué pasó?

- A) Hay clientes repetidos en la tabla de clientes, y el `JOIN` elimina sus ventas duplicadas.
- B) Hay ventas del último día sin confirmar, y el `JOIN` las excluye hasta que se confirmen.
- C) Hay ventas de clientes que no están en la tabla de clientes, y el `JOIN` las descarta.
- D) Hay clientes con la ciudad vacía, y el `JOIN` descarta sus ventas al no poder mostrarla.

<details><summary>Respuesta</summary>

**C.** `JOIN` conserva solo las filas que encuentran pareja y no avisa. Los clientes repetidos harían subir el total. Una ciudad vacía no elimina la fila. Con `LEFT JOIN` aparecen las ventas sin cliente.

</details>

**4.** Un data lake guarda las ventas en Parquet, en carpetas por fecha: `ventas/fecha=2026-03-01/`. Todas las consultas filtran por fecha. Alguien propone dividir además por `cliente_id`, que tiene 2 millones de valores. ¿Qué va a pasar?

- A) Los archivos van a ocupar menos espacio, porque las ventas de un cliente se parecen entre sí.
- B) Las consultas por fecha van a ser más rápidas, porque cada archivo contiene menos filas que antes.
- C) Las consultas por fecha van a tardar lo mismo, porque el motor ignora la segunda división.
- D) Se crean millones de archivos muy pequeños, y listarlos y abrirlos va a tardar más que leer las ventas.

<details><summary>Respuesta</summary>

**D.** Dividir ayuda cuando la columna tiene pocos valores y se usa en los filtros. Con 2 millones de clientes, cada día queda partido en miles de archivos. Para buscar por cliente alcanza con ordenar las filas dentro de cada fecha.

</details>

**5.** Un pipeline limpia las ventas antes de cargarlas y no guarda lo que envió la fuente. Un mes después, el equipo descubre que la regla de limpieza borraba las devoluciones. La fuente solo conserva 7 días. ¿Qué cambio evita que vuelva a pasar?

- A) Guardar el resultado limpio en Parquet, que conserva los tipos y la fecha de cada carga.
- B) Cargar primero los datos como llegan y limpiarlos después, en una tabla aparte.
- C) Probar la regla de limpieza con un día de datos antes de correrla con el mes completo.
- D) Pedir a la fuente que conserve los datos durante 30 días en lugar de 7.

<details><summary>Respuesta</summary>

**B.** Con los datos crudos se corrige la regla y se vuelve a transformar. Probar un día ayuda, pero no protege de un error que nadie nota. Los 30 días dependen de otro equipo y solo mueven el límite.

</details>

**6.** Una app bancaria muestra el saldo de una cuenta y lo actualiza con cada compra. Hoy consulta un warehouse y tarda 2 segundos. La empresa también quiere un reporte de compras por ciudad al final del día. ¿Qué diseño conviene?

- A) El saldo y las compras en el warehouse, con más capacidad durante las horas de mayor uso.
- B) El saldo y las compras en PostgreSQL, porque el reporte lee los mismos datos que la app.
- C) El saldo en el data lake y las compras en el warehouse, porque el lake responde rápido con pocos datos.
- D) El saldo en una base como PostgreSQL, y una copia de las compras en el warehouse para el reporte.

<details><summary>Respuesta</summary>

**D.** Leer y cambiar un registro es trabajo de una base transaccional. Sumar millones de compras es trabajo de un warehouse. Si el reporte corre en la base de la app, compite con las personas que están pagando.

</details>

## Entrega

Los ejercicios 2 y 3. Los archivos `.duckdb`, `lecturas.csv` y `lecturas.parquet` no se suben: se generan al correr.
