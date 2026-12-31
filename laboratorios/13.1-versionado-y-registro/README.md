# 13.1 Versionado de modelos y registro

> Objetivo: decidir con una regla qué modelo va a producción, saber de dónde salió cada versión y volver a la anterior en todas las réplicas.

**Lectura previa:** ["MLOps: Continuous delivery and automation pipelines in machine learning"](https://docs.cloud.google.com/architecture/mlops-continuous-delivery-and-automation-pipelines-in-machine-learning), Google Cloud. Lee hasta el nivel 1.

**Referencias:**

- [Model Registry (MLflow)](https://mlflow.org/docs/latest/ml/model-registry/)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 10: Infrastructure and Tooling for MLOps

## Contexto

### Qué guarda el registro

Si tienes un archivo `modelo_final_v2.joblib`, no sabes con qué datos se entrenó ni quién lo aprobó. El registro de modelos guarda cada versión con sus métricas, la huella de los datos y el commit del código. Una versión nueva no borra las anteriores.

### Alias

Un alias es un nombre que apunta a una versión. El código carga `tarifa-servicio@champion` y no un número.

| Alias | Versión a la que apunta |
|---|---|
| `champion` | La que se usa hoy en producción |
| `challenger` | La candidata a reemplazarla |
| `anterior` | La que estaba antes, para volver |

### Regla de promoción

El challenger reemplaza al champion solo si se equivoca menos con los mismos datos y el intervalo de esa mejora no incluye el cero. Es la misma regla de la clase 11.2. La decisión se guarda en la versión, también cuando no se aprueba.

### Rollback

Volver a la versión anterior son tres pasos:

1. Mover el alias.
2. Reiniciar todas las réplicas.
3. Comprobar que todas sirven la misma versión.

Una réplica es una copia del servicio, y cada una lee el alias solo cuando arranca. Si mueves el alias y reinicias una sola, dos personas que piden el mismo viaje reciben tarifas distintas.

### Entrega continua

La integración continua corre las pruebas en cada cambio. La entrega continua hace un paso más: construye la imagen y la publica con su versión. Si la nueva falla, vuelves a usar la imagen anterior.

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

**1.** El modelo en producción (champion) se equivoca 4.16 dólares. El candidato (challenger) se equivoca 4.10, con los mismos viajes. La mejora real puede estar entre −0.05 y 0.17. Cambiar de modelo obliga a repetir las pruebas de tres equipos. ¿Lo cambias?

- A) No, porque la mejora puede ser cero y cambiar cuesta.
- B) No, y borro el candidato para que nadie lo use por error.
- C) Sí, porque el rango está casi todo por encima de cero.
- D) Sí, porque se equivoca menos.

<details><summary>Respuesta</summary>

**A.** El rango incluye el 0, así que no hay evidencia de que el candidato sea mejor. Se deja guardado con su resultado, para no repetir la misma prueba en unos meses.

</details>

**2.** El modelo nuevo da precios absurdos. Mueves el alias `champion` a la versión anterior en MLflow. Una hora después, la mitad de los clientes sigue viendo precios absurdos. ¿Por qué?

- A) La versión anterior tiene el mismo error que la nueva. Hay que volver a una más antigua.
- B) El alias tarda en llegar a todas las réplicas. En unas horas todas van a usar la versión anterior.
- C) MLflow mantiene el alias en las dos versiones hasta que se borra la nueva del registro.
- D) Algunas réplicas no se reiniciaron, y siguen con el modelo que cargaron al arrancar.

<details><summary>Respuesta</summary>

**D.** El alias cambió en el registro, no en la memoria del servicio. El rollback termina cuando todas las réplicas responden con la misma versión. Por eso conviene que la respuesta incluya la versión que la calculó.

</details>

**3.** Un auditor pregunta con qué datos se entrenó el modelo que rechazó un crédito en marzo. Con cada decisión guardaste la versión del modelo que la tomó. ¿Cómo lo averiguas?

- A) Busco el modelo que está hoy en producción, y veo sus datos.
- B) Busco esa versión en MLflow, y ahí veo con qué datos se entrenó.
- C) Busco el código que había en marzo, y veo qué tabla lee hoy.
- D) Busco los créditos de marzo, que son los datos más parecidos.

<details><summary>Respuesta</summary>

**B.** Cada versión en MLflow guarda la huella de los datos y el commit del código. El modelo de hoy puede ser otro. Y la tabla que lee el código pudo haber cambiado desde marzo.

</details>

**4.** El código del servicio dice "carga la versión 7 del modelo `precios`". Para cambiar de versión hay que editar el código, esperar que alguien lo revise y desplegar. La última vez que hubo que volver a la versión anterior, tardaron 40 minutos. ¿Cómo haces que sea más rápido?

- A) El código se despliega sin revisión cuando solo cambia el número.
- B) El código tiene las dos versiones y escoge una con un `if`.
- C) El código carga `precios@champion` en lugar de un número.
- D) El código carga siempre la versión con el número más alto.

<details><summary>Respuesta</summary>

**C.** `champion` es un alias, un nombre que apunta a una versión. Para volver a la anterior, mueves el alias en MLflow y reinicias el servicio. Cargar siempre la más alta pone en producción modelos que nadie aprobó. El `if` también obliga a editar y desplegar.

</details>

**5.** Antes de publicar un modelo, lo cargas desde MLflow y lo mides con los mismos datos de prueba. El registro dice que se equivoca 4.10 dólares, y a ti te sale 4.60. ¿Qué haces?

- A) Lo publico y corrijo el registro en MLflow, porque 4.60 es el resultado más reciente.
- B) Lo entreno con otras semillas hasta que me salga 4.10.
- C) Busco qué es distinto: los datos, el código, las librerías o la forma de medir.
- D) Lo publico, porque una diferencia de 0.50 puede ser casualidad.

<details><summary>Respuesta</summary>

**C.** El mismo modelo con los mismos datos tiene que dar lo mismo. Si no da, algo cambió, y ese cambio también va a estar en producción. No es casualidad, porque nada se sorteó otra vez. Entrenar hasta que salga 4.10 cambia el modelo y esconde el problema.

</details>

**6.** Un equipo publica cada imagen de su servicio con la etiqueta `latest`. La de hoy falla y quieren volver a la de ayer, pero no pueden. ¿Por qué?

- A) Porque `latest` tarda un día en cambiar a la imagen nueva.
- B) Porque Docker borra la imagen anterior cada vez que se publica otra.
- C) Porque `latest` se puede descargar una sola vez en cada máquina.
- D) Porque `latest` ahora es la de hoy, y la de ayer se quedó sin nombre.

<details><summary>Respuesta</summary>

**D.** La imagen de ayer puede seguir guardada, pero no hay cómo saber cuál es. Con una etiqueta distinta para cada una, como `servicio:1.4.2-a3f9c1`, volver es levantar la etiqueta anterior.

</details>

## Entrega

Los archivos `ciclo_fraude.py` y `flota.py`, y una captura de MLflow con las versiones de `fraude-servicio`, sus alias y sus etiquetas.
