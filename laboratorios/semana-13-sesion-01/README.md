# Semana 13, Sesión 1: Despliegue en producción: versionado y registro de modelos

> Objetivo de la sesión: versionar y registrar el modelo desplegado de tu proyecto, explicando qué problema resuelve un registro de modelos frente a sobrescribir el mismo archivo cada vez que se reentrena.

**Lectura previa de esta sesión:** ["What Is Model Governance?"](https://www.ibm.com/think/topics/model-governance), IBM.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 10: Infrastructure and Tooling for MLOps.

## Requisitos antes de esta sesión

Nada nuevo que instalar. El registro de modelos es parte del mismo servidor de MLflow que usas desde la Semana 11: se levanta solo al iniciar el Codespace, en el puerto 5050 (si no responde, `bash .devcontainer/mlflow-server.sh`). Los scripts lo encuentran por la variable `MLFLOW_TRACKING_URI`. Los laboratorios de hoy son scripts.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es la gobernanza de modelos, y qué componentes la forman?**

Es el conjunto de políticas, procesos y controles que aseguran que los modelos de aprendizaje automático sean confiables, trazables, auditables y cumplan requisitos técnicos, de negocio y regulatorios durante todo su ciclo de vida. Sus componentes abarcan el inventario centralizado de modelos, la gestión de riesgos y sesgos, el control de versiones y aprobaciones antes de pasar a producción, la documentación y el monitoreo continuo tras el despliegue (criterio general basado en la práctica descrita por IBM).

**El artículo pide un inventario central de modelos. ¿Qué datos tendría que tener ese inventario sobre cada modelo, y para qué los necesita alguien que no lo entrenó?**

Debe registrar el identificador y versión del modelo, propósito de negocio, propietario o responsable, origen y versión de los datos, métricas de evaluación, fecha y estado de despliegue, dependencias y criterios de aprobación. Quien no entrenó el modelo necesita esos datos para auditar decisiones, diagnosticar fallos en producción, reproducir resultados o revertir una versión defectuosa sin depender de la memoria del autor.

## Pregunta de apertura

La sesión pasada, tu servicio cargaba `modelo.joblib`. Si la semana que viene reentrenas y vuelves a exportar, el archivo se reemplaza. Si mañana un usuario reclama por una predicción de hoy, ¿cómo sabrías qué modelo la produjo? ¿Y cómo volverías al modelo anterior si el nuevo resulta peor?

Sin un registro, sobrescribir `modelo.joblib` destruye la trazabilidad: no es posible saber qué artefacto generó una tarifa pasada ni restaurar el anterior si el nuevo degrada. Con un registro de modelos cada entrenamiento crea una versión inmutable vinculada a su corrida y métricas; el servicio devuelve `version_modelo` en cada respuesta y un alias (`produccion`) permite volver en segundos a una versión previa y reiniciar el servicio.

## Ejercicio 1: la tarifa, con registro

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). Es el servicio de la tarifa de la sesión pasada, ahora con el modelo en el registro de MLflow en vez de un archivo. [`registrar_modelo.py`](./starter/ejercicio1/registrar_modelo.py) entrena la red neuronal con el número de neuronas que le pases y la registra como una versión nueva del modelo `tarifa-taxis`. [`promover.py`](./starter/ejercicio1/promover.py) pone el alias `produccion` en la versión que le pases. [`versiones.py`](./starter/ejercicio1/versiones.py) lista las versiones con su error y sus alias (no lo modifiques). [`servicio.py`](./starter/ejercicio1/servicio.py) carga la versión que tiene el alias `produccion`. Los 4 `TODO`: registrar, promover, cargar desde el registro y responder qué versión calculó cada tarifa.

Desde la carpeta del ejercicio, corre todo una vez antes de tocar nada:

```
python registrar_modelo.py 64
python versiones.py
python promover.py 1
pytest -v
```

**Respuesta 1 (antes de los TODO):** `registrar_modelo.py` dice `Version None`, `versiones.py` no imprime nada y `promover.py` termina con un error. ¿Qué dice el error, y qué te dice sobre lo que hay en el registro?

Antes de resolver los TODO, `promover.py` intenta consultar el alias `produccion` sin haber registrado el modelo ni asignado alias y lanza `RestException: INVALID_PARAMETER_VALUE: Registered model alias produccion not found.` (o que el modelo registrado no existe). Esto confirma que el registro todavía no contiene ninguna versión de `tarifa-taxis` ni el alias `produccion`.

**Respuesta 2 (TODO 1):** registra dos versiones, una con 64 neuronas y otra con 8. Antes de correr `versiones.py`, ¿cuántas versiones esperas ver, y qué pasó con la primera cuando registraste la segunda?

Se esperan dos versiones (1 y 2). Al registrar la segunda versión (8 neuronas, MAE 1,1877), la versión 1 (64 neuronas, MAE 1,1695) permanece intacta en el registro con su corrida, parámetros y artefacto; ninguna sobrescribe a la otra.

**Respuesta 3 (TODO 2 y 3):** pon `produccion` en la versión 2 y levanta el servicio (`uvicorn servicio:app --port 8000`). ¿Qué versión dice `/salud`? Ahora mueve el alias a la versión 1 sin reiniciar uvicorn: ¿qué versión responde el servicio? ¿Y después de reiniciarlo?

Con `produccion` en la versión 2, `/salud` responde `{"estado":"ok","modelo_cargado":true,"version_modelo":"2"}`. Tras mover el alias a la versión 1 sin reiniciar uvicorn, `/salud` sigue respondiendo `"version_modelo":"2"` porque el modelo se carga una sola vez al arrancar el proceso. Después de reiniciar uvicorn, `/salud` responde `"version_modelo":"1"`.

**Respuesta 4 (TODO 4):** las pruebas usan un modelo de prueba y una versión inventada, `"7"`, sin servidor de MLflow. ¿Qué prueba falla antes del `TODO 4`, y qué comprueba que el `/salud` no comprobaba?

Antes del `TODO 4` falla `test_cada_prediccion_dice_que_version_la_calculo`, porque `/predecir` solo devolvía `{"tarifa_estimada": 20.0}` sin `version_modelo`. Esa prueba verifica que cada respuesta de inferencia lleve trazabilidad de la versión que calculó esa tarifa concreta, algo que `/salud` por sí solo no garantiza en los registros de predicciones.

**Lo que respondió el servicio:**

Para el viaje de Midtown a JFK Airport (`2026-11-05 08:30`, 26,4 km, 2 pasajeros, tarjeta):
- Con la versión 2 (red de 8 neuronas, MAE 1,1877): `{"tarifa_estimada":69.98,"version_modelo":"2"}`.
- Con la versión 1 (red de 64 neuronas, MAE 1,1695): `{"tarifa_estimada":70.07,"version_modelo":"1"}`.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Pendiente de la votación individual en clase. Las opciones A–D no están en el enunciado.

**Tu razonamiento:**

Pendiente del enunciado y de la opción elegida en clase.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Pendiente de discusión en pareja.

## Ejercicio 2: el ciclo de vida del modelo de fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El equipo de fraude entrena modelos candidatos cada tanto, y quiere una regla: una versión llega a `produccion` solo si detecta más fraudes (mayor recall al umbral de 0.10) que la que está ahí. [`ciclo_fraude.py`](./starter/ejercicio2/ciclo_fraude.py) entrena tres candidatos, registra cada uno y decide si lo promueve. Los pasos 1 a 3 tienen `TODO`: registrar una versión con sus métricas, leer la métrica de una versión y averiguar qué versión está en producción. Los pasos 4 (decidir y mover el alias) y 5 (etiquetar la versión con el resultado) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python ciclo_fraude.py`.

**Respuesta 1:** ¿qué versión quedó en producción, y por qué no la última que se registró?

Quedó en producción la versión 2 (`gradient-boosting`, recall 0,661 y precisión 0,429 al umbral 0,10). La versión 1 (`logistica`, recall 0,644, precisión 0,304) fue aprobada al no existir modelo previo; la versión 2 la superó en recall y tomó el alias `produccion`; la versión 3 (`logistica-muy-regularizada`, recall 0,102, precisión 0,667) no superó 0,661 y fue rechazada.

**Respuesta 2:** la regresión logística muy regularizada tiene la mayor precisión de las tres. ¿Por qué la regla la rechazó? ¿Qué tendría que cambiar en la regla si la empresa decide que las falsas alarmas cuestan más que los fraudes no detectados?

La regla promueve únicamente por mejora estricta de `recall` (detectar más fraudes); con recall 0,102 deja pasar casi 9 de cada 10 fraudes aunque su precisión sea 0,667. Si las falsas alarmas costaran más que los fraudes omitidos, la regla debería comparar precisión, F-beta (con beta < 1) o directamente el costo total esperado (minimizar costo en lugar de maximizar solo recall).

**Respuesta 3:** abre el modelo `fraude-pagos` en la interfaz de MLflow (puerto 5050, pestaña **Models**). Si dentro de un mes alguien pregunta por qué la versión 3 nunca llegó a producción, ¿dónde está la respuesta?

Está en las etiquetas (`tags`) de la versión 3 en `fraude-pagos` (`validacion=rechazada`, `comparada_con=2`) junto con el enlace a su corrida (`70507a8cfb67`, recall 0,1017 frente a 0,6610 de la versión 2).

**Si terminas antes:** vuelve a correr `python ciclo_fraude.py`. ¿Cuántas versiones hay ahora, y cuál está en producción? ¿Es lo que esperabas?

Al ejecutar de nuevo `ciclo_fraude.py`, se crearon las versiones 4, 5 y 6 (seis versiones en total) y la versión 2 siguió en producción. Es lo esperado: la regla exige mejora estricta (`>`), de modo que el segundo `gradient-boosting` (versión 5, mismo recall 0,6610) empata y queda etiquetado como `validacion=rechazada`, `comparada_con=2`.

## Ejercicio 3: el registro de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el servicio que construiste la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: el modelo, en el registro

- `servicio/registrar_modelo.py`: entrena tu modelo final, guarda su métrica principal en la corrida y lo registra como una versión nueva de un modelo con el nombre de tu proyecto. Cada vez que lo corres crea una versión; ninguna reemplaza a otra.
- `servicio/promover.py`: pone el alias `produccion` en la versión que le pases.
- Al menos dos versiones registradas (por ejemplo, con dos valores de un hiperparámetro), y una de ellas con el alias `produccion`.

Corre los scripts desde `psets/proyecto/` como módulos (`python -m servicio.registrar_modelo`), para que encuentren `modelado/`.

### Entregable 2: el servicio sabe qué versión sirve

- El script que exportaba el modelo (Semana 12) ahora exporta la versión con el alias `produccion`, y guarda su número junto al modelo (por ejemplo, en `servicio/modelo_version.txt`). La imagen lleva los dos archivos adentro: el contenedor no necesita llegar al servidor de MLflow.
- `/salud` y cada predicción responden `version_modelo`.
- Una prueba en `servicio/test_api.py` que compruebe que la predicción incluye la versión, con un modelo de prueba y una versión inventada.

### Entregable 3: `docs/despliegue.md`

Agrega la sección **Versionado y registro**: cómo se llama tu modelo en el registro, qué versión está en producción y con qué métrica, con qué criterio se mueve el alias, y los pasos para volver a la versión anterior.

**¿Con qué criterio decides que una versión nueva de tu modelo pasa a producción? ¿Quién lo decide en tu proyecto, y dónde queda registrada la decisión?**

En el flujo del laboratorio (`grantmatch-laboratorios`, sin tocar el alias `champion` del proyecto grupal) una versión pasa al alias `produccion` solo si mejora la Average Precision en validación interna agrupada por publicación (y, al operar con datos completos, mantiene el costo esperado y supera las pruebas). En el ensayo local se registraron v1 (`min_samples_leaf=10`, AP 0,2731) y v2 (`min_samples_leaf=20`, AP 0,2740), verificando promoción a v2 y reversión a v1. La decisión la aprueba el responsable del modelado junto con curación y queda en MLflow y en [`docs/despliegue.md`](../proyecto_aplicado/docs/despliegue.md).

**Si tu servicio corre en un contenedor sin acceso al servidor de MLflow, ¿cómo sabe qué versión está sirviendo?**

El script [`servicio/exportar.py`](../proyecto_aplicado/servicio/exportar.py) consulta `grantmatch-laboratorios@produccion` en MLflow durante la construcción, exporta el artefacto a `servicio/modelo.joblib` y guarda el número de versión en `servicio/modelo_version.txt`. El `Dockerfile` copia ambos archivos dentro de la imagen y `servicio/api.py` lee `modelo_version.txt` al arrancar para devolver `version_modelo` en `/salud` y `/predecir`.

## Antes de la próxima sesión

**Lectura:** ["Machine learning model monitoring: Best practices"](https://www.datadoghq.com/blog/ml-model-monitoring-in-production-best-practices/), Datadog.

Tu servicio responde en unos milisegundos, `/salud` dice que todo está bien, y cada tarifa dice qué versión la calculó. ¿Qué le pasa a un modelo que responde rápido pero cada vez peor? ¿Cómo te enterarías?

Un servicio puede estar sano a nivel de infraestructura (baja latencia, HTTP 200) y al mismo tiempo degradarse silenciosamente en precisión o calibración porque cambiaron los datos o las reglas del mundo real. Para enterarse hay que registrar cada predicción con un identificador único, cruzarla después con la verdad real (cobros o etiquetas confirmadas) para medir el desempeño en el tiempo y vigilar señales tempranas mientras llegan esas etiquetas.
