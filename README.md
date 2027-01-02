# Fundamentos de Ciencia de Datos: End to End

En este curso aprenderás a llevar un proyecto de ciencia de datos desde el problema de negocio hasta servir las predicciones del mejor modelo en producción, las cuales se usan para una toma de decisiones inteligente.

Este repositorio contiene los laboratorios y PSets del curso.

Si eres de MSDS solo realizarás los laboratorios.

## Para comenzar

1. Haz clic en **Fork**, arriba a la derecha, y créalo en tu cuenta de GitHub.
2. Todo tu trabajo va en tu fork. No hagas push a este repositorio. Cuando abras un pull request, revisa que la base sea tu fork: GitHub propone por defecto este repositorio.
3. Prepara tu ambiente (más abajo).


## Fases del proyecto (solo para pregrado)

El curso sigue las siete fases de un proyecto de ciencia de datos. Cada PSet entrega una parte del proyecto.

| Fase | Clases | PSet |
|---|---|---|
| 1. Formular | 01.1 a 02.2 | 1. Propuesta y diseño |
| 2. Datos | 03.1 a 07.2 | 2. Pipeline de datos |
| 3. Features | 08.2 a 09.2 | 3. Experimentación y selección |
| 4. Modelo | 10.1 a 11.2 | 3. Experimentación y selección |
| 5. Desplegar | 12.1 a 13.1 | 4. Despliegue, monitoreo y comunicación |
| 6. Monitorear | 13.2, 14.1 y 15.1 | 4. Despliegue, monitoreo y comunicación |
| 7. Comunicar | 14.2 y 16.1 | 4. Despliegue, monitoreo y comunicación |

## Clases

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
| 10.2 | [Experimentos con MLflow I: baseline, modelos lineales y ensambladores](./laboratorios/10.2-experimentos-mlflow-1/README.md) |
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

## Laboratorios

Cada carpeta tiene un `README.md`. Desde la 03.1 hay también una carpeta `starter/` con los archivos de los ejercicios de cada laboratorio. En las dos primeras semanas trabajas sobre el mismo README. 

Estructura de los README:

| Parte | Información |
|---|---|
| Lectura previa | Lectura de la clase, y referencias para consultar |
| Contexto | Lo que hace falta saber para resolver los ejercicios |
| Ejercicio 1 | Pair programming en clase |
| Ejercicios 2 y 3 | Laboratorio que debes hacer |
| Preguntas | Seis preguntas de opción múltiple, con su respuesta. En los integradores 07.2 y 15.2 hay un caso de práctica para el examen. Sus respuestas las publico antes del examen |
| Entrega | Lo que debes subir a tu fork |

En los laboratorios con código:

- Los archivos del ejercicio 1 corren sin resolver. Córrelos primero y mira qué sale.
- En los ejercicios 2 y 3, algunos archivos se detienen y te dicen qué falta. Complétalo y vuelve a correrlos.
- Lo que tienes que escribir está marcado con `TODO` o con el número del paso.
- Los ejercicios 2 y 3 dicen `OK` o `revisa` por cada paso. No borres la comprobación.
- Antes de subir un notebook, usa **Restart** y después **Run All**.

## Ambiente

Las dos primeras semanas no necesitan instalar nada. Desde la 03.1 hay dos opciones.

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

Si usas VS Code con la extensión Dev Containers, abre tu fork y elige **Reopen in Container**. Queda igual que el Codespace!

Si no usas VS Code:

Instala [Docker Desktop](https://www.docker.com/products/docker-desktop/), [Terraform](https://developer.hashicorp.com/terraform/install), Java 17 y Python 3.11. Después, desde la raíz de tu fork, crea un ambiente virtual e instala las librerías:

```
python3.11 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

En Windows, los dos primeros comandos son `py -3.11 -m venv .venv` y `.venv\Scripts\activate`. El servidor de MLflow no corre solo en tu computador: desde la 10.2 lo levantas con Docker, como dice ese laboratorio.

## Servicios

En el Codespace solo MLflow corre siempre. Los demás los levanta cada laboratorio desde su carpeta.

| Servicio | Clases | Puerto | Cómo se levanta |
|---|---|---|---|
| Postgres y pgAdmin | 04.1 | 5432 y 8085 (5433 en el ejercicio 2, 5434 en el 3) | `docker compose` y Terraform |
| Kestra | 04.2, y opcional en la 14.1 | 8080 | `docker compose` |
| Spark UI | 06.2 y PSet 2 | 4040 | `python3 ejercicio1_ventas.py --ui`. Existe solo mientras el script corre |
| Redpanda (Kafka) | 07.1 | 9092 | `docker compose` |
| MLflow | 10.2 en adelante | 5050 | Solo, al iniciar el Codespace |
| API de predicción | 12.2 y 13.1 | 8000 y 8001 | `uvicorn` o `docker run` |

`docker compose down` apaga los contenedores y conserva los datos. Con `-v` se borran. `docker ps` muestra qué está corriendo: si el Codespace se pone lento, empieza por ahí.

## Actualizar tu fork

1. En tu fork, **Sync fork → Update branch**.
2. En tu copia, `git pull`.
3. Si cambió `requirements.txt`, corre `pip install -r requirements.txt`. Si cambió `.devcontainer/`, reconstruye el contenedor.

## NO debes subir

- Contraseñas, tokens ni credenciales. Van en un archivo `.env`, que está en `.gitignore`. Si subes una por error, cámbiala: borrarla con otro commit no la saca del historial.
- Datos descargados, modelos (`.joblib`), bases (`.duckdb`) ni el registro de MLflow. Se regeneran con el código.
