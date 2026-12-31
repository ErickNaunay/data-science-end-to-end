# PSet 2: Pipeline de datos end-to-end

**Se asigna:** clase 04.1. **Se entrega:** clase 07.2. **Clases que usa:** 03.2 a 07.2.

En el PSet 1 definiste un proyecto de ciencia de datos, justificaste su viabilidad y determinaste qué datos necesitas. En este PSet debes construir la infraestructura y la tubería de datos que alimentarán ese proyecto.

El objetivo es implementar un pipeline ELT reproducible desde la fuente hasta Snowflake utilizando Kestra, dbt y Spark.

Al finalizar debes tener:

**Fuente → Kestra → Raw → dbt → Bronze → dbt → Silver → dbt → Gold → Spark → OBT → Parquet**

Este PSet termina con datos limpios, modelados y preparados para las siguientes etapas del proyecto. La OBT se exporta a `pset_2/data/obt.parquet`, que es la entrada de los PSets 3 y 4.

## 1. Arquitectura

Diseña e implementa una arquitectura en la que Snowflake sea el destino de los datos.

Kestra debe encargarse de la ingesta y la orquestación. dbt debe realizar las transformaciones y construir las capas Bronze, Silver y Gold. Spark debe utilizarse para construir una One Big Table (OBT) a partir de los datos procesados.

La infraestructura local debe definirse en el archivo `docker-compose.yml` e incluir, como mínimo, Kestra con su base de datos, como en la clase 04.2. Spark corre con PySpark, como en la 06.2, en tu máquina o dentro de la imagen que ejecuta Kestra: no hace falta un servicio de Spark en el compose. dbt Core corre con `dbt-snowflake`, que ya está en `requirements.txt`.

**Incluye un diagrama de la arquitectura implementada.**

Crea la cuenta de prueba de Snowflake cuando empieces la ingesta, después de la clase 05.2. Dura 30 días y alcanza hasta la entrega, en la 07.2. Antes de eso puedes armar el flujo de Kestra y el proyecto de dbt con DuckDB, como en las clases 04.2 y 06.1.

## 2. Ingesta con Kestra

Construye un flujo en Kestra que extraiga los datos de la fuente de tu proyecto y los cargue en Snowflake. Como en la clase 04.2, cada tarea corre un script de Python dentro de un contenedor. El script carga Raw con `write_pandas`, como `cargar_snowflake.py` de la 05.2.

Las credenciales llegan al contenedor como secretos de Kestra (variables `SECRET_*` en base64, como `SECRET_ALMACEN_CLAVE` en la 04.2), y sus valores van en `.env`. Si tu cuenta no acepta usuario y contraseña sin MFA, crea un [token de acceso programático](https://docs.snowflake.com/en/user-guide/programmatic-access-tokens) y úsalo en lugar de la contraseña, en `SNOWFLAKE_PASSWORD`: funciona igual en el script, en Kestra y en dbt. `SNOWFLAKE_PASSCODE` sirve solo para correr `cargar_snowflake.py` a mano.

La ingesta debe poder realizarse sin intervención manual.

Debes implementar y poder explicar:

- Trigger y frecuencia de ejecución
- Manejo de errores y retries
- Backfill de datos históricos.

Los datos originales deben almacenarse en un esquema Raw.

Cada capa tiene una sola responsabilidad:

| Capa | Quién la escribe | Qué contiene |
|---|---|---|
| Raw | Kestra | Los datos tal como llegaron, con la fecha de carga |
| Bronze | dbt | Las mismas filas, con nombres y tipos correctos |
| Silver | dbt | Datos limpios, sin duplicados y con las fuentes unidas |
| Gold | dbt | Star schema |
| OBT | Spark | Una tabla ancha para el modelo |

## 3. Calidad y limpieza de datos

Analiza la calidad de los datos antes de transformarlos.

Como mínimo, debes revisar la completitud, la unicidad, la precisión, la consistencia y la validez.

No basta con limpiar los datos. Debes justificar las decisiones tomadas.

Para los problemas principales, documenta:

| Problema | Evidencia | Acción | Justificación |
|---|---|---|---|
| IDs duplicados | 120 registros | Conservar registro más reciente | Representa la última actualización |

Las transformaciones de limpieza deben realizarse con dbt para generar la capa Silver.

## 4. Modelado dimensional con dbt

A partir de Silver construye una capa Gold siguiendo un star schema.

Debes definir claramente el grano de la tabla de hechos y construir las dimensiones necesarias para tu proyecto.

**Incluye un diagrama del modelo dimensional.**

Tu proyecto de dbt debe utilizar `source()` y `ref()` para gestionar las dependencias entre modelos e incluir pruebas de calidad relevantes, como `not_null`, `unique` y `relationships`.

El proyecto es como los de la clase 06.1. Solo cambia `profiles.yml`: el adaptador es Snowflake y las credenciales se leen de las variables de entorno con `env_var`, nunca escritas en el archivo. El nombre del perfil es el `profile` de tu `dbt_project.yml`, y el warehouse y la base son los que crea tu script de carga:

```yaml
pset_2:
  target: dev
  outputs:
    dev:
      type: snowflake
      account: "{{ env_var('SNOWFLAKE_ACCOUNT') }}"
      user: "{{ env_var('SNOWFLAKE_USER') }}"
      password: "{{ env_var('SNOWFLAKE_PASSWORD') }}"
      warehouse: CURSO_WH
      database: CURSO
      schema: ANALITICA
      threads: 4
```

¡Los tests deben validar las reglas de tus datos y del problema de negocio!

## 5. OBT con Spark

Utiliza Spark para construir una One Big Table a partir de las tablas Gold. Lee Gold con el conector de Python, el mismo de `cargar_snowflake.py` (`fetch_pandas_all()` devuelve un DataFrame de pandas), pásalas a PySpark con `spark.createDataFrame` y construye la OBT como en la clase 06.2.

La OBT debe integrar la información necesaria para alimentar el futuro modelo de ciencia de datos.

Debes definir su grano y validar que los joins no hayan introducido duplicados ni hayan modificado incorrectamente el número de observaciones.

Si corres Spark en el Codespace o en tu máquina, la Spark UI queda en el puerto 4040 mientras la sesión esté abierta. Déjala abierta al final, como hace `--ui` en la 06.2. Ahí ves cada job que lanza tu script: si una tabla se lee más de una vez, decide si conviene `cache()`.

El resultado debe almacenarse nuevamente en Snowflake, con `write_pandas`, y exportarse a `pset_2/data/obt.parquet`. Ese archivo no se sube (`pset_*/data/` está en `.gitignore`), así que el README dice cómo regenerarlo.

En el documento debes explicar cuándo utilizarías el star schema y cuándo la OBT en tu proyecto.

## 6. Batch vs. streaming

Tu pipeline se implementará mediante procesamiento por lotes.

Justifica esta decisión considerando la frecuencia con la que se generan los datos y la latencia que realmente requiere el problema de negocio.

Explica también qué tendría que cambiar en el caso de uso para justificar una arquitectura de streaming.

**NO debes implementar streaming.**

## Documento técnico

Entrega un documento técnico de hasta 6 páginas, sin contar los anexos.

El documento debe explicar tu implementación y las decisiones tomadas, NO definir teóricamente qué son Kestra, dbt, Spark o Snowflake.

Debe contener:

### 1. Arquitectura

Diagrama de la infraestructura y explicación del flujo de datos.

### 2. Ingesta

Fuente, frecuencia, granularidad, proceso de carga, retries y estrategia de backfill para crear Raw.

### 3. Data Quality

Problemas encontrados, evidencia y decisiones de limpieza.

Utiliza métricas concretas. Por ejemplo:

> El 4.3% de los registros no tenía `customer_id`.

### 4. Transformaciones y modelado

Explica la construcción de Bronze, Silver y Gold. Define el grano de la tabla de hechos y presenta el esquema de estrella.

### 5. Spark y OBT

Explica cómo construiste la OBT, cuál es su grano, cómo validaste los joins y cómo la exportaste a Parquet.

### 6. Batch vs. streaming

Justifica por qué el batch es suficiente actualmente y bajo qué condiciones utilizarías streaming.

### 7. Limitaciones

Documenta problemas de datos o de arquitectura que aún no se hayan resuelto.

## Repositorio

El repositorio debe permitir reproducir el pipeline.

La estructura del repo:

```
pset_2/
├── docker-compose.yml
├── .env.example
├── README.md
├── kestra/
├── dbt/
│   └── profiles.yml
├── spark/
├── data/            obt.parquet, no se sube
└── docs/
```

El `README.md` debe explicar cómo levantar la infraestructura, cómo ejecutar Kestra, dbt y Spark, y cómo regenerar `data/obt.parquet`.

¡No subas contraseñas, tokens ni credenciales al repositorio!

## Entregables

| Entregable | Requisito |
|---|---|
| Repositorio | Código del pipeline y README |
| Documento técnico | Máximo 6 páginas |
| Arquitectura | Diagrama de infraestructura |
| Snowflake | Raw, Bronze, Silver, Gold y OBT |
| Kestra | Ingesta, retry y backfill funcionando |
| dbt | Limpieza, star schema y tests |
| Spark | Construcción de la OBT, guardada en Snowflake y exportada a `data/obt.parquet` |

**Nombre del documento:** `PSet2_memo_<apellido_1>_<apellido_2>.pdf`

## Rúbrica

| Criterio | Peso |
|---|---|
| Kestra, ingesta y orquestación para Raw | 15% |
| Calidad y limpieza de datos | 20% |
| dbt y arquitectura Bronze/Silver/Gold | 15% |
| Star schema | 15% |
| Spark y OBT | 15% |
| Infraestructura y reproducibilidad | 10% |
| Documento técnico y decisiones de arquitectura | 10% |
| Total | 100% |
