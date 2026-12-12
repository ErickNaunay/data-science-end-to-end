# Semana 13, Sesión 2: Monitoreo en producción I: métricas de rendimiento

> Objetivo de la sesión: definir las métricas de monitoreo del modelo de tu proyecto en producción, distinguiendo métricas de sistema (latencia, disponibilidad) de métricas de modelo (desempeño).

**Lectura previa de esta sesión:** ["Machine learning model monitoring: Best practices"](https://www.datadoghq.com/blog/ml-model-monitoring-in-production-best-practices/), Datadog.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 8: Data Distribution Shifts and Monitoring.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Los laboratorios de hoy son scripts. El Ejercicio 1 no necesita levantar uvicorn: `simular_noviembre.py` le manda las peticiones al servicio con `TestClient`, como las pruebas.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿por qué no alcanza con vigilar la salud y el volumen de peticiones del servicio? ¿Qué hay que medir además?**

Un servicio puede responder HTTP 200 en pocos milisegundos mientras las predicciones se degradan silenciosamente por cambios en los datos de entrada o en la relación con la variable objetivo. Además de las métricas operativas del sistema (latencia, tasa de errores, disponibilidad), hay que monitorear métricas de desempeño del modelo frente a la verdad real, la distribución de las salidas (predicciones) y la calidad/deriva de las variables de entrada (criterio alineado con las buenas prácticas de monitoreo de Datadog).

**El artículo dice que la verdad (ground truth) a veces llega con demora, o no llega. ¿Qué propone medir mientras tanto?**

Mientras llegan las etiquetas reales, se deben vigilar métricas indirectas (proxies): distribución de probabilidades o predicciones emitidas, tasa de alertas o decisiones positivas, deriva estadística de las features de entrada, tasas de valores faltantes o categorías nuevas y señales de retroalimentación del usuario o negocio.

## Pregunta de apertura

Tu servicio responde en unos milisegundos, `/salud` dice que todo está bien, y cada tarifa dice qué versión la calculó. ¿Qué le pasa a un modelo que responde rápido pero cada vez peor? ¿Cómo te enterarías?

El modelo sufre degradación silenciosa: los indicadores de infraestructura siguen en verde, pero los usuarios reciben estimaciones erróneas y reclaman o pierden confianza. Solo te enteras registrando cada predicción con un identificador único, uniéndola luego con el valor real cobrado y midiendo el error por período (junto con señales tempranas de entrada y salida).

## Ejercicio 1: la tarifa, instrumentada

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). Es el servicio de la tarifa con la versión 1 del modelo (la red de 64 neuronas), ahora con dos agregados. Un middleware (una función que corre alrededor de cada petición) mide cuánto tarda cada predicción y con qué código responde; `/metricas` resume esas mediciones. Y cada predicción queda guardada en `predicciones.jsonl`, con un identificador que la app guarda junto al viaje. [`simular_noviembre.py`](./starter/ejercicio1/simular_noviembre.py) manda al servicio los 1156 viajes de noviembre y escribe `cobros.csv`, lo que el sistema de cobros anotó al terminar cada viaje: el identificador de la predicción y la tarifa cobrada (no lo modifiques). [`desempeno.py`](./starter/ejercicio1/desempeno.py) une las dos cosas y calcula el error por semana. Los 4 `TODO`: medir la latencia, resumir las métricas, guardar cada predicción y calcular el error por semana.

Desde la carpeta del ejercicio, corre todo una vez antes de tocar nada:

```
python entrenar.py
python simular_noviembre.py
python desempeno.py
pytest -v
```

**Respuesta 1 (antes de los TODO):** los 1156 viajes recibieron su tarifa. ¿Qué dicen `/metricas` y `desempeno.py`? ¿Qué podrías afirmar sobre el servicio en noviembre?

Antes de resolver los TODO, `/metricas` devuelve un diccionario vacío (`{}`), `desempeno.py` termina con `No hay predicciones.jsonl: el servicio no esta guardando sus predicciones.` y `pytest` falla las dos pruebas (`FileNotFoundError` y `KeyError: 'peticiones'`). Con esa salida solo consta que el servicio contestó, pero no se puede afirmar nada sobre latencia, errores ni precisión real en noviembre.

**Respuesta 2 (TODO 1 y 2):** antes de correr la simulación, ¿qué latencia p95 esperas, y cuántos errores de validación? ¿Esperas que la latencia cambie entre la primera y la última semana del mes?

*Hipótesis previa:* al correr en local con `TestClient` y un MLP pequeño, la latencia p95 debería estar en pocos milisegundos y estable entre semanas, y los errores de validación deberían ser exactamente 3 (las tres peticiones mal formadas de `simular_noviembre.py`), con 0 errores de servidor. *Resultado observado:* 1.159 peticiones totales, 3 errores de validación (422), 0 errores de servidor, p50 = 5,66 ms y p95 = 6,72 ms.

**Respuesta 3 (TODO 3):** el servicio devuelve `id_prediccion` y lo guarda en el registro. ¿Para qué lo necesita el sistema de cobros? ¿Qué pasaría si solo se guardaran la fecha y la tarifa estimada?

El sistema de cobros guarda `id_prediccion` junto a la tarifa cobrada para realizar un cruce exacto 1 a 1 (`pd.merge`) al terminar el viaje. Si solo se guardaran fecha y tarifa estimada habría ambigüedad con viajes simultáneos o montos iguales y se perdería la correspondencia exacta para calcular el MAE.

**Respuesta 4 (TODO 4):** el MAE en prueba de la versión 1 fue 1.17. Antes de correr `desempeno.py`, ¿qué esperas para cada semana de noviembre?

*Hipótesis previa:* si el mundo no cambió respecto al entrenamiento, todas las semanas deberían rondar USD 1,17–1,30. *Resultado observado:* las dos primeras semanas se mantuvieron cerca de la referencia (1,18 y 1,34), pero desde el 16 de noviembre el MAE saltó a 4,29 y 4,30 (3,67x y 3,68x la referencia).

**Lo que mostró el monitoreo:**

- **Métricas del sistema:** 1.159 peticiones, 3 errores de validación (422), 0 errores de servidor (≥500), latencia p50 = 5,66 ms, latencia p95 = 6,72 ms.
- **Desempeño por semana (`desempeno.py`, referencia MAE = 1,17):**

| Semana | Viajes | MAE (USD) | Veces la referencia |
|---|---:|---:|---:|
| 2026-11-02 | 291 | 1,18 | 1,01 |
| 2026-11-09 | 318 | 1,34 | 1,15 |
| 2026-11-16 | 308 | 4,29 | 3,67 |
| 2026-11-23 | 239 | 4,30 | 3,68 |

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Pendiente de la votación individual en clase. Las opciones A–D no están en el enunciado.

**Tu razonamiento:**

Pendiente del enunciado y de la opción elegida en clase.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Pendiente de discusión en pareja.

## Ejercicio 2: el fraude, cuando la verdad tarda tres semanas

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El servicio de fraude guardó los 5874 pagos que evaluó en noviembre en [`predicciones_fraude.csv`](./starter/ejercicio2/predicciones_fraude.csv): la probabilidad, si mandó el pago a revisión y cuánto tardó. Un fraude se confirma cuando el titular de la tarjeta reclama el cobro, entre 2 y 21 días después; los confirmados están en [`contracargos.csv`](./starter/ejercicio2/contracargos.csv). Hoy es 14 de diciembre. [`monitoreo_fraude.py`](./starter/ejercicio2/monitoreo_fraude.py) arma el reporte del mes. Los pasos 1 a 3 tienen `TODO`: la latencia p95 por día, la tasa de alertas por semana y los fraudes confirmados hasta hoy. Los pasos 4 (el recall de las semanas cuyos fraudes ya se confirmaron) y 5 (las alertas) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python monitoreo_fraude.py`.

**Respuesta 1:** el reporte da tres tipos de alerta. ¿Cuáles son de sistema y cuáles de modelo? ¿El día de la latencia alta coincide con alguna semana de recall bajo?

- **Alerta de sistema:** latencia p95 de `78,2 ms` el `2026-11-10` (> 50 ms).
- **Alertas de modelo:** indirecta por tasa de alertas baja en las semanas del `2026-11-16` (`0,050`) y `2026-11-23` (`0,046`), y directa por caída de recall a `0,276` en la semana madura del `2026-11-16` (frente a referencia `0,661`).
El pico de latencia del `2026-11-10` ocurrió en la semana del `2026-11-09`, cuyo recall se mantuvo normal (`0,736`); no coincide con la caída del modelo que comienza la semana siguiente.

**Respuesta 2:** la tasa de alertas se puede calcular el mismo día; el recall, tres semanas después. ¿Qué semana mostró primero el problema la tasa de alertas, y cuándo lo confirmó el recall? ¿Por qué la tasa de alertas no alcanza para decir que el modelo empeoró?

La tasa de alertas cayó por debajo del 75 % de la referencia (`0,0569`) ya en la semana del `2026-11-16` (`0,0503`), y continuó baja en la del `2026-11-23` (`0,0456`). El recall solo pudo confirmar el problema de la semana del `2026-11-16` (`0,276`, 21 detectados de 76 fraudes) el `2026-12-13` (21 días después de su domingo `2026-11-22`). La tasa de alertas no basta por sí sola porque también podría bajar si realmente hubiera menos fraude en el tráfico, sin que el modelo hubiera empeorado.

**Respuesta 3:** ¿por qué el reporte no muestra el recall de la semana del 23 de noviembre, si ya hay fraudes confirmados de esa semana?

Porque la semana del `2026-11-23` termina el domingo `2026-11-29` y, con una demora máxima de 21 días para contracargos, recién madura el `2026-12-20`. Al `2026-12-14` el denominador de fraudes está incompleto y calcular recall daría una estimación sesgada (artificialmente distinta a la real).

**Si terminas antes:** cambia `HOY` a `"2026-11-30"` y vuelve a correr. ¿Qué semanas tienen recall? ¿Desde qué día el reporte puede mostrar la caída del recall de la semana del 16?

Evaluando con `hoy="2026-11-30"` (sin alterar la constante oficial `HOY = "2026-12-14"`), solo tiene recall la semana del `2026-11-02` (`0,767`, 56/73), aunque las alertas indirectas de las semanas del `16` y `23` ya aparecen. La caída del recall de la semana del `2026-11-16` se puede mostrar desde el `2026-12-13` (domingo `2026-11-22` + 21 días), comprobado al evaluar `recall_por_semana(..., "2026-12-13")`.

## Ejercicio 3: el monitoreo de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el servicio de las dos sesiones anteriores. Esta vez no hay plantilla.

### Entregable 1: el servicio, instrumentado

- Un middleware que mida la latencia y el código de cada predicción, y una ruta `/metricas` con, al menos, la cantidad de peticiones, los errores de validación, los errores de servidor y la latencia p50 y p95.
- Cada predicción queda en un registro (un archivo JSONL en `monitoreo/`, por ejemplo) con su identificador, el momento, la versión del modelo, la entrada y la salida. Lo que haga falta para unirla después con la verdad tiene que estar en ese registro.
- Pruebas en `servicio/test_api.py` que comprueben que una predicción queda registrada y que `/metricas` separa los errores de validación de los de servidor, con un registro temporal (`tmp_path`).

### Entregable 2: `monitoreo/desempeno.py`

Une el registro con la verdad de tu proyecto y calcula la métrica de la Semana 11 por período (día o semana) y por versión. Si en tu proyecto la verdad no llega, o llega muy tarde, define una métrica que se pueda calcular antes y explica qué te dice y qué no.

### Entregable 3: `docs/monitoreo.md`

Una tabla con cada métrica que vigilas: si es de sistema o de modelo, de dónde sale, cuándo se conoce y con qué umbral alerta.

**¿Cuánto tarda en llegar la verdad en tu proyecto, y qué métrica te avisa mientras tanto?**

En GrantMatch los vínculos publicación–financiamiento se confirman cuando el equipo de curación revisa la lista semanal o se publican registros definitivos (demora operativa estimada de 1 a 4 semanas). Mientras tanto, [`monitoreo/desempeno.py`](../proyecto_aplicado/monitoreo/desempeno.py) calcula con `resumen_proxy` la tasa de recomendación sobre el umbral operativo y la probabilidad media por semana y versión, complementado con las métricas documentadas en [`docs/monitoreo.md`](../proyecto_aplicado/docs/monitoreo.md).

**¿Qué falla de tu modelo no vería ninguna de tus métricas de sistema?**

Ninguna métrica de `/salud` o `/metricas` (latencia p50/p95, errores 422 o 5xx) detectaría que el modelo deje de priorizar vínculos verdaderos por cambios en la taxonomía de campos académicos (`work_field_name` / `award_field_name`) o en la antigüedad típica de nuevos programas de financiamiento: el servicio seguiría respondiendo 200 en pocos milisegundos mientras cae la Average Precision.

## Antes de la próxima sesión

**Lectura:** ["Data Drift vs. Concept Drift and Why Monitoring for Them is Important"](https://medium.com/whylabs/data-drift-vs-concept-drift-and-why-monitoring-for-them-is-important-a68c08b141f0), WhyLabs.

Desde el 16 de noviembre, el modelo de la tarifa se equivoca casi cuatro veces más que en prueba. Los viajes que recibe el servicio son del mismo tipo que los de octubre: las mismas zonas, las mismas distancias, las mismas horas. ¿Qué cambió, entonces? ¿Lo hubieras detectado mirando solo los viajes que llegan?

Cambió la relación entre las entradas y el objetivo (`P(y|X)`), es decir, **concept drift** (por ejemplo, un aumento en la tarifa base o por kilómetro). Como la distribución de las entradas (`P(X)`) no cambió, mirar solo los viajes entrantes (data drift) no lo habría detectado; solo se descubre al cruzar las predicciones con los cobros reales.
