# PSets

Los cuatro PSets construyen un solo proyecto. Cada uno entrega la siguiente etapa, y el PSet 4 es el proyecto final.

| PSet | Qué entregas | Se asigna | Se entrega | Clases que usa |
|---|---|---|---|---|
| [1. Propuesta y diseño](./pset-01/README.md) | Memo y pitch de negocio | 02.2 | 04.1 | 01.2, 02.1 y 02.2 |
| [2. Pipeline de datos](./pset-02/README.md) | De la fuente a la OBT en Snowflake, exportada a Parquet | 04.1 | 07.2 | 03.2 a 07.2 |
| [3. Experimentación y selección](./pset-03/README.md) | Modelo registrado en MLflow, con evidencia | 08.2 | 12.1 | 08.2 a 11.2 |
| [4. Despliegue, monitoreo y comunicación](./pset-04/README.md) | Despliegue, monitoreo, reentrenamiento y resultado de negocio | 12.1 | 15.2 | 12.1 a 15.1 |

En la clase 16.1 presentas el proyecto completo. La guía está en [`16.1-presentacion-ejecutiva`](../laboratorios/16.1-presentacion-ejecutiva/README.md).

En pregrado, los cuatro valen 25% de la nota final, 6.25% cada uno.

## Dónde va tu trabajo

En la raíz de tu fork, con las carpetas que pide cada enunciado:

```
data-science-end-to-end/
├── pset_1/            memo y pitch
├── pset_2/            pipeline de datos (data/obt.parquet no se sube)
├── pset_3/            experimentos
└── proyecto_final/    todo junto, en el PSet 4
```

Los enunciados de `psets/` no se modifican.

## Dónde se practica cada parte

| Lo que pide el PSet | Clase |
|---|---|
| Etapas del proyecto y qué deja cada una | 01.2 |
| Formular el problema, el umbral y la métrica de negocio | 02.1 |
| Comparar ideas y escribir riesgos comprobables | 02.2 |
| Docker y `docker-compose.yml` | 03.2 y 04.1 |
| Kestra: script en contenedor, trigger, retries y backfill | 04.2 |
| Calidad de datos con evidencia | 05.1 |
| Carga en Snowflake con `write_pandas` | 05.2 |
| Bronze, Silver, Gold y star schema con dbt | 06.1 |
| OBT con Spark y validación de joins | 06.2 |
| Batch o streaming | 07.1 |
| EDA, Z-score, Pearson o Spearman | 08.2 |
| Features sin fuga y pipeline | 09.1 y 09.2 |
| Esquema de validación y métricas | 10.1 |
| MLflow, línea base y candidatos | 10.2 |
| Tuning, corridas anidadas y LLM | 11.1 |
| Pruebas estadísticas y registro del ganador | 11.2 |
| Batch u online, pruebas y CI | 12.1 |
| API, `/salud`, contrato, respaldo y registro de predicciones | 12.2 |
| Promoción, rollback y publicación de la imagen con una etiqueta | 13.1 |
| Tablero en un notebook y unión con la verdad | 13.2 |
| PSI con umbral, calibración, alertas y reentrenamiento con aprobación | 14.1 |
| Documento técnico y presentación ejecutiva | 14.2 |
| Subgrupos con mínimo de casos, criterios de retirada e interruptor | 15.1 |

## Cómo entregar

Haz commit y push, y marca la entrega con un tag:

```
git tag pset-02
git push origin pset-02
```

Califico lo que está en ese tag. Si corriges algo antes de la fecha, muévelo:

```
git tag -f pset-02
git push -f origin pset-02
```

Antes del tag, corre cada notebook con **Restart** y **Run All**, y prueba tu README en una carpeta nueva.

No subas contraseñas, tokens ni credenciales. Van en un archivo `.env`, que está en `.gitignore`.
