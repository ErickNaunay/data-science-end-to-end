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

**1.** El challenger tiene un MAE de 4.10 y el champion, de 4.16. Los dos se midieron con los mismos viajes. El intervalo del 95% de la mejora va de −0.05 a 0.17. Cambiar de modelo obliga a repetir las pruebas de tres equipos. ¿Qué haces?

- A) Dejo el champion y borro el challenger, para que nadie lo promueva por error.
- B) Dejo el champion y registro por qué no cambié: la mejora puede ser cero y el cambio tiene un costo.
- C) Promuevo el challenger en una réplica de cada tres, para que los dos modelos atiendan viajes.
- D) Promuevo el challenger: su error es menor y el intervalo está casi todo por encima de 0.

<details><summary>Respuesta</summary>

**B.** El intervalo incluye el 0, así que no hay evidencia de que el challenger sea mejor. Se guarda con su resultado: sirve para no repetir la misma prueba y para comparar la próxima versión.

</details>

**2.** El modelo nuevo da precios absurdos. Mueves el alias `champion` a la versión anterior en MLflow. Una hora después, la mitad de los clientes sigue viendo precios absurdos. ¿Qué pasó?

- A) Algunas réplicas no se reiniciaron, y siguen con el modelo que cargaron al arrancar.
- B) La versión anterior tiene el mismo error que la nueva. Hay que volver a una más antigua.
- C) MLflow mantiene el alias en las dos versiones hasta que se borra la nueva del registro.
- D) El alias tarda en llegar a todas las réplicas. En unas horas todas van a usar la versión anterior.

<details><summary>Respuesta</summary>

**A.** El alias cambió en el registro, no en la memoria del servicio. El rollback termina cuando todas las réplicas responden con la misma versión. Por eso conviene que la respuesta incluya la versión que la calculó.

</details>

**3.** Un auditor pregunta con qué datos se entrenó el modelo que rechazó un crédito en marzo. Cada decisión se guardó con la versión del modelo. ¿Por dónde llegas a la respuesta?

- A) Del commit que estaba en la rama principal en marzo a los datos que lee ese código hoy.
- B) Del alias `champion` a la versión activa, y ahí a los datos con que se entrenó.
- C) De la fecha del rechazo a los créditos de marzo, que son los datos más parecidos.
- D) De la versión a la corrida que la creó, y ahí a la huella de los datos.

<details><summary>Respuesta</summary>

**D.** El alias muestra el modelo de hoy, que puede ser otro. El código en marzo pudo leer una tabla que después cambió. La cadena solo funciona si cada paso se guardó: decisión, versión, corrida, datos y código.

</details>

**4.** El servicio carga siempre `precios` versión 7, escrita en el código. Cada vez que hay un modelo mejor, alguien edita el número, espera la revisión y despliega. El último rollback tardó 40 minutos. ¿Qué cambio reduce ese tiempo?

- A) Cargar siempre la versión más alta, para que cada modelo nuevo entre solo, sin editar el número.
- B) Quitar la revisión del código cuando el cambio sea solo el número de la versión.
- C) Cargar `precios@champion`, para cambiar de versión moviendo el alias y reiniciando.
- D) Guardar las dos versiones en la imagen, y elegir una con un `if` en el código del servicio.

<details><summary>Respuesta</summary>

**C.** El alias separa la decisión de qué modelo se usa del código que lo sirve. Cargar la versión más alta publica un modelo que nadie aprobó. El `if` también obliga a editar el código y desplegar.

</details>

**5.** El challenger se midió con los pagos de junio y el champion, con los de mayo. El costo del challenger es 10% menor. El equipo quiere promoverlo hoy. ¿Qué respondes?

- A) Que falta medir el challenger también en mayo, y promediar sus dos resultados.
- B) Que falta medir los dos con los mismos pagos, porque los meses pueden ser distintos.
- C) Que lo promueva y mida otra vez en julio, porque siempre se puede volver al champion.
- D) Que lo promueva, porque 10% es una mejora grande y junio es el mes más reciente.

<details><summary>Respuesta</summary>

**B.** Con meses distintos, la diferencia mezcla el modelo con el mes. El promedio del challenger en dos meses sigue sin compararse con el champion en junio. Hay que correr los dos sobre los mismos casos, que el challenger no haya visto al entrenar.

</details>

**6.** Un equipo publica cada imagen de su servicio con la etiqueta `latest`. La de hoy falla y quieren volver a la de ayer. ¿Qué problema encuentran y qué cambian para la próxima?

- A) `latest` apunta a la imagen de ayer. La próxima vez esperan un día antes de publicar otra.
- B) `latest` no se puede descargar dos veces. La próxima vez borran la imagen local antes de volver.
- C) No saben qué imagen era la de ayer. La próxima vez usan una etiqueta por versión, con el commit.
- D) La imagen de ayer se borró. La próxima vez guardan una copia de cada imagen en otra máquina.

<details><summary>Respuesta</summary>

**C.** Cada publicación mueve `latest` a la imagen nueva. La de ayer puede seguir en el registro, pero sin un nombre que la distinga. Con `servicio:1.4.2-a3f9c1`, volver es levantar la etiqueta anterior.

</details>

## Entrega

Los archivos `ciclo_fraude.py` y `flota.py`, y una captura de MLflow con las versiones de `fraude-servicio`, sus alias y sus etiquetas.
