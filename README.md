# Fundamentos de Ciencia de Datos: End to End

Laboratorios y PSets del curso. Vas a llevar un proyecto de ciencia de datos desde el problema de negocio hasta un modelo en producción.

## Antes de empezar

1. Haz clic en **Fork**, arriba a la derecha, y créalo en tu cuenta de GitHub.
2. Todo tu trabajo va en tu fork. No hagas push a este repositorio.
3. Prepara tu ambiente (más abajo).

## Clases

El número indica la semana y la clase: `11.2` es la segunda clase de la semana 11.

| Clase | Tema |
|---|---|
| 01.1 | [Introducción al curso](./laboratorios/01.1-introduccion/README.md) |
| 01.2 | [Ciclo de vida de un proyecto de ciencia de datos](./laboratorios/01.2-ciclo-de-vida/README.md) |
| 02.1 | [Formulación de problemas de negocio y métricas de éxito](./laboratorios/02.1-formulacion-y-metricas/README.md) |
| 02.2 | [Diseño de proyectos: viabilidad, riesgos y gestión de expectativas](./laboratorios/02.2-viabilidad-y-riesgos/README.md) |
| 03.1 | [Git y GitHub para gestión de proyectos](./laboratorios/03.1-git-y-github/README.md) |
| 03.2 | [Contenedores con Docker](./laboratorios/03.2-contenedores-docker/README.md) |
| 04.1 | [Infraestructura como código con Terraform](./laboratorios/04.1-infraestructura-terraform/README.md) |
| 04.2 | [Orquestación con Kestra](./laboratorios/04.2-orquestacion-kestra/README.md) |
| 05.1 | [Calidad de datos: diagnóstico y limpieza](./laboratorios/05.1-calidad-de-datos/README.md) |
| 05.2 | [OLAP: data warehouse y data lake](./laboratorios/05.2-warehouse-y-lake/README.md) |
| 06.1 | [Modelado analítico con dbt](./laboratorios/06.1-modelado-dbt/README.md) |
| 06.2 | [Procesamiento por lotes con Spark](./laboratorios/06.2-lotes-spark/README.md) |
| 07.1 | [Procesamiento en tiempo real con Kafka](./laboratorios/07.1-tiempo-real-kafka/README.md) |
| 07.2 | [Laboratorio Integrador I](./laboratorios/07.2-integrador-datos/README.md) |
| 08.1 | Evaluación de medio semestre |
| 08.2 | [Exploración y visualización de datos](./laboratorios/08.2-exploracion/README.md) |
| 09.1 | [Ingeniería de características](./laboratorios/09.1-ingenieria-de-features/README.md) |
| 09.2 | [Pipeline reproducible de features](./laboratorios/09.2-pipeline-de-features/README.md) |
| 10.1 | [Esquemas de validación y métricas de evaluación](./laboratorios/10.1-validacion-y-metricas/README.md) |
| 10.2 | [Experimentos con MLflow I: línea base y ensamblajes](./laboratorios/10.2-experimentos-mlflow-1/README.md) |
| 11.1 | [Experimentos con MLflow II: redes neuronales, LLM y ajuste](./laboratorios/11.1-experimentos-mlflow-2/README.md) |
| 11.2 | [Selección del modelo ganador](./laboratorios/11.2-seleccion-del-modelo/README.md) |
| 12.1 | [Patrones de despliegue: predicción por lotes o en línea](./laboratorios/12.1-batch-u-online/README.md) |
| 12.2 | [Servicio de predicción: contrato, contenedor y respaldo](./laboratorios/12.2-servicio-de-prediccion/README.md) |
| 13.1 | [Versionado de modelos y registro](./laboratorios/13.1-versionado-y-registro/README.md) |
| 13.2 | [Monitoreo I: sistema y rendimiento del modelo](./laboratorios/13.2-monitoreo-rendimiento/README.md) |
| 14.1 | [Monitoreo II: deriva y reentrenamiento](./laboratorios/14.1-monitoreo-deriva/README.md) |
| 14.2 | [Comunicación de resultados](./laboratorios/14.2-comunicacion/README.md) |
| 15.1 | [Ética operativa y criterios de retirada](./laboratorios/15.1-etica-y-retirada/README.md) |
| 15.2 | [Laboratorio Integrador II](./laboratorios/15.2-integrador-modelo/README.md) |
| 16.1 | [Presentación ejecutiva](./laboratorios/16.1-presentacion-ejecutiva/README.md) |
| 16.2 | Examen final |

Los PSets están en [`psets/`](./psets/README.md).

## Laboratorios

Cada carpeta tiene un `README.md`. Los laboratorios con código, de la 03.1 a la 15.2, tienen además una carpeta `starter/` con los archivos.

| Parte | Quién la hace |
|---|---|
| Ejercicio 1 | Lo hacemos juntos en clase. Cubre todo el tema |
| Ejercicio 2 y Ejercicio 3 | Los haces tú, con otros datos. Aplican lo del ejercicio 1 |
| Preguntas | Para estudiar. La respuesta está plegada |
| Entrega | Lo que tienes que subir |

En los laboratorios con código:

- Los archivos del ejercicio 1 corren sin resolver. Córrelos primero y mira qué sale.
- En los ejercicios 2 y 3, algunos archivos se detienen y te dicen qué paso falta. Complétalo y vuelve a correrlos.
- Lo que tienes que escribir está marcado con `TODO` o con el número del paso.
- Los ejercicios 2 y 3 dicen `OK` o `revisa` por cada paso. No borres la comprobación.
- Antes de subir un notebook, usa **Restart** y después **Run All**.

## Ambiente

Las dos primeras semanas no necesitan instalar nada. Desde la 03.1 hay dos opciones, y las dos llegan al mismo ambiente.

### Opción A: GitHub Codespaces (recomendada)

Es una máquina en la nube con VS Code en el navegador y todo instalado.

1. Activa [GitHub Education](https://education.github.com/pack) con tu correo de la universidad. Sube tu cuota mensual.
2. En tu fork: **Code → Codespaces → Create codespace on master**.
3. La primera vez tarda varios minutos. Cuando la terminal diga `Ambiente listo.`, puedes trabajar.

Para no perder trabajo ni cuota:

- **Detén el Codespace al terminar**, en [github.com/codespaces](https://github.com/codespaces). Se apaga solo después de 30 minutos, y consume hasta entonces.
- **Haz commit y push seguido.** Un Codespace sin usar por 30 días se borra.
- **Usa 4 núcleos solo cuando levantes Kestra**, en la 04.2. Para lo demás alcanzan 2.
- **Las páginas se abren desde la pestaña Ports**, no en el `localhost` de tu navegador.

Si algo falla, `bash .devcontainer/verificar.sh` dice qué herramienta no responde.

### Opción B: tu computador

Instala [Docker Desktop](https://www.docker.com/products/docker-desktop/), [Terraform](https://developer.hashicorp.com/terraform/install), Java 17 y Python 3.11. Después, desde la raíz de tu fork:

```
pip install -r requirements.txt
```

Si usas VS Code con la extensión Dev Containers, abre tu fork y elige **Reopen in Container**. Queda igual que el Codespace.

## Servicios

En el Codespace solo MLflow corre siempre. Los demás se levantan desde la carpeta que dice el laboratorio y se apagan con `docker compose down`.

| Servicio | Clases | Puerto |
|---|---|---|
| Postgres y pgAdmin | 04.1 | 5432 y 8085 |
| Kestra | 04.2, y opcional en la 14.1 | 8080 |
| Redpanda (Kafka) | 07.1 | 9092 |
| MLflow | 10.2 en adelante | 5050 |
| API de predicción | 12.2 y 13.1 | 8000 y 8001 |

`docker compose down` conserva los datos. Con `-v` se borran. `docker ps` muestra qué está corriendo: si el Codespace se pone lento, empieza por ahí.

## Actualizar tu fork

1. En tu fork, **Sync fork → Update branch**.
2. En tu copia, `git pull`.
3. Si cambió `requirements.txt`, corre `pip install -r requirements.txt`. Si cambió `.devcontainer/`, reconstruye el contenedor.

## Cuidado, por seguridad no deben subir:

- Contraseñas, tokens ni credenciales. Van en un archivo `.env`, que está en `.gitignore`.
- Datos descargados, modelos (`.joblib`), bases (`.duckdb`) ni el registro de MLflow. Se regeneran con el código.
