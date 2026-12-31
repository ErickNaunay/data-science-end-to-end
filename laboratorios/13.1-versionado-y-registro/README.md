# 13.1 Versionado de modelos y registro

> Objetivo: decidir con una regla qué modelo va a producción, saber de dónde salió cada versión y volver a la anterior en todas las réplicas.

**Lectura previa:** ["MLOps: Continuous delivery and automation pipelines in machine learning"](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning), Google Cloud. Lee hasta el nivel 1.

**Referencias:**

- [Model Registry (MLflow)](https://mlflow.org/docs/latest/ml/model-registry/)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 10: Infrastructure and Tooling for MLOps

## Contexto

### Qué guarda el registro

Un archivo `modelo_final_v2.joblib` no dice con qué datos se entrenó ni quién lo aprobó. El registro guarda cada versión con su corrida, sus métricas, la huella de los datos y el commit. Las versiones no se borran ni se reemplazan.

### Alias

Un alias es un nombre que apunta a una versión. El código carga `tarifa-servicio@champion` y no un número.

| Alias | Versión a la que apunta |
|---|---|
| `champion` | La que está en producción |
| `challenger` | La que quiere reemplazarla |
| `anterior` | La que estaba antes, para volver |

### Regla de promoción

El challenger reemplaza al champion solo si se equivoca menos con los mismos datos, y el intervalo de esa mejora no incluye el cero. Es la misma regla de la clase 11.2. La decisión queda escrita en la versión, también cuando es un rechazo.

### Rollback

Volver a la versión anterior son tres pasos:

1. Mover el alias.
2. Reiniciar todas las réplicas.
3. Comprobar que todas sirven la misma versión.

Una réplica es una copia del servicio. Cada una lee el alias al arrancar. Si mueves el alias y reinicias solo una, dos usuarios con el mismo viaje reciben tarifas distintas.

### Entrega continua

La integración continua prueba cada cambio. La entrega continua, además, construye la imagen y la publica con su versión. El rollback de la imagen es levantar la etiqueta anterior.

## Ejercicio 1: registro del modelo de tarifas

**Carpeta:** [`ejercicio1/`](./starter/ejercicio1/), con el servidor de MLflow levantado.

1. Completa el linaje (`TODO 1`). Registra la primera versión y promuévela:

   ```
   cd laboratorios/13.1-versionado-y-registro/starter/ejercicio1
   python registro.py entrenar 60 2
   python registro.py promover 1
   ```

2. Levanta dos réplicas, cada una en su terminal:

   ```
   uvicorn servicio:app --port 8000
   uvicorn servicio:app --port 8001
   ```

3. Corrige la regla (`TODO 2`) y guarda la versión que sale (`TODO 3`). Registra dos versiones más:

   ```
   python registro.py entrenar 100 3
   python registro.py promover 2
   python registro.py entrenar 100 4
   python registro.py promover 3
   ```

   La versión 3 tiene menos error que la 2. Revisa el intervalo antes de decidir.

4. Reinicia solo la réplica del puerto 8001 y consulta `/salud` en las dos.
5. Agrega la versión a la respuesta (`TODO 4`), programa el rollback (`TODO 5`) y córrelo. Reinicia las dos réplicas y revisa `python registro.py versiones`.
6. Lee `publicar-imagen.yml`: construye y publica la imagen de la clase 12.2 cuando creas una etiqueta.

## Ejercicio 2: registrar y promover con una regla

**Carpeta:** [`ejercicio2/`](./starter/ejercicio2/). Todo el código va en `ciclo_fraude.py`.

1. Registra un candidato y devuelve su versión.
2. Busca la versión que tiene un alias.
3. Calcula el intervalo de la mejora en el costo.
4. Promueve solo si la mejora es clara.
5. Etiqueta la decisión, también el rechazo.

```
python ciclo_fraude.py
python comprobar.py
```

## Ejercicio 3: rollback en todas las réplicas

**Carpeta:** [`ejercicio3/`](./starter/ejercicio3/). La versión 2 del modelo de alquileres se entrenó con un archivo dañado y cobra de menos en Cumbayá. Todo el código va en `flota.py`.

1. Encuentra el linaje de una predicción.
2. Lista las predicciones que hay que corregir.
3. Mueve el alias a la versión anterior.
4. Revisa si todas las réplicas sirven el champion.
5. Haz el rollback completo.

```
python preparar_registro.py
python flota.py
python comprobar.py
```

## Preguntas

**1.** El challenger tiene un MAE de 4.10 y el champion de 4.16. El intervalo de la mejora es [−0.05, 0.17]. ¿Qué haces?

- A) Lo promuevo, porque su MAE es menor.
- B) Lo promuevo a la mitad de las réplicas para siempre.
- C) Borro el challenger del registro, porque perdió.
- D) Dejo el champion, porque la mejora puede ser cero.

<details><summary>Respuesta</summary>

**D.** Cambiar de modelo tiene riesgo y costo. Sin evidencia de mejora no se justifica. La versión se queda en el registro con su rechazo.

</details>

**2.** Mueves el alias a la versión anterior y la mitad de los usuarios sigue recibiendo precios malos. ¿Qué pasó?

- A) El alias tarda unas horas en propagarse.
- B) Algunas réplicas no se reiniciaron y siguen con el modelo que cargaron.
- C) La versión anterior tiene el mismo error.
- D) El registro guardó dos versiones con el mismo alias.

<details><summary>Respuesta</summary>

**B.** El alias se lee al arrancar. El rollback termina cuando todas las réplicas responden la misma versión.

</details>

**3.** Un auditor pregunta con qué datos se entrenó el modelo que rechazó un crédito en marzo. Guardaste la versión en cada decisión. ¿Dónde está la respuesta?

- A) En el código del servicio, en la rama principal.
- B) En el promedio de las métricas de marzo.
- C) En la corrida de esa versión, con la huella de los datos y el commit.
- D) En el modelo que está hoy en producción.

<details><summary>Respuesta</summary>

**C.** De la decisión sale la versión, de la versión la corrida, y de la corrida los datos y el código.

</details>

**4.** ¿Por qué el servicio carga `precios@champion` y no `precios` versión 7?

- A) Porque así se cambia de versión sin cambiar ni volver a desplegar el código.
- B) Porque el alias carga más rápido que el número.
- C) Porque el número cambia cada vez que se reinicia el servicio.
- D) Porque MLflow no permite cargar una versión por su número.

<details><summary>Respuesta</summary>

**A.** El número fijo obliga a editar el código en cada promoción y en cada rollback.

</details>

**5.** El challenger se midió con los pagos de junio y el champion con los de mayo. El challenger tiene 10% menos de costo. ¿Qué concluyes?

- A) Que hay que promoverlo, porque 10% es una mejora grande.
- B) Nada todavía: hay que medir los dos con los mismos pagos.
- C) Que hay que promoverlo y medir otra vez en julio.
- D) Que el champion se degradó y hay que retirarlo.

<details><summary>Respuesta</summary>

**B.** Junio pudo ser un mes más fácil. La comparación pareada usa los mismos casos para los dos.

</details>

**6.** Un equipo publica cada imagen con la etiqueta `latest`. La de hoy falla. ¿Cuál es el problema?

- A) Que `latest` ocupa más espacio en el registro.
- B) Que `latest` no se puede descargar en otra máquina.
- C) Que Docker no guarda imágenes con la misma etiqueta.
- D) Que no saben qué imagen tenían antes para volver a ella.

<details><summary>Respuesta</summary>

**D.** Cada publicación mueve `latest`. Con la versión y el commit en la etiqueta, volver es levantar la anterior.

</details>

## Entrega

Los archivos `ciclo_fraude.py` y `flota.py`, y una captura de MLflow con las versiones de `fraude-servicio`, sus alias y sus etiquetas.
