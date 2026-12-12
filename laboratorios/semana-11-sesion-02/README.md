# Semana 11, Sesión 2: Esquemas de validación y evaluación de modelos

> Objetivo de la sesión: seleccionar un esquema de validación adecuado al contexto de los datos de tu proyecto (aleatorio, temporal, por grupo) y elegir la métrica de evaluación correcta según el costo relativo de cada tipo de error.

**Lectura previa de esta sesión:** ["How Metrics (and LLMs) Can Trick You: A Field Guide to Paradoxes"](https://towardsdatascience.com/how-metrics-and-llms-can-trick-you-a-field-guide-to-paradoxes/), Towards Data Science.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Chip Huyen, capítulo 6 (desarrollo y evaluación de modelos offline).

## Requisitos antes de esta sesión

Nada nuevo que instalar: todo lo de hoy está en scikit-learn. Ten a mano tu `pipeline_proyecto.py` y el modelo final que elegiste la sesión pasada. Los laboratorios de hoy son notebooks, como los de la Semana 10 y la sesión pasada.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es la paradoja de la exactitud (accuracy paradox)? ¿Qué métricas recomienda en su lugar?**

Con clases desbalanceadas, predecir siempre la mayoría produce alta exactitud aunque nunca se detecte un positivo. Examinaría precisión, recall y F1, además de la matriz de confusión.

**El artículo cita la ley de Goodhart: "cuando una medida se convierte en objetivo, deja de ser una buena medida". ¿Qué ejemplo da, y qué tiene que ver con elegir un modelo por una sola métrica?**

El ejemplo de resúmenes muestra que optimizar ROUGE premia repetir fragmentos de la referencia aunque se pierda la idea central. En fraude vigilaría tanto omisiones como falsas alarmas y su costo. [Lectura consultada](https://singularityfeed.com/how-metrics-and-llms-can-trick-you-a-field-guide-to-paradoxes/)

## Pregunta de apertura

La sesión pasada elegiste el modelo con menor error sobre los 595 viajes de prueba. ¿Cuánto cambiaría ese error si la división hubiera sido otra? ¿Lo viste en algún lado del registro?

Con otra división la estimación varía por muestreo. Al cambiar la semilla de 42 a 7 en la sesión pasada el MAE de boosting cambió unos USD 0,09.

## Ejercicio 1: tres formas de validar el mismo modelo

Notebook: [`starter/ejercicio1_validacion.ipynb`](./starter/ejercicio1_validacion.ipynb), sobre [`starter/viajes_features.csv`](./starter/viajes_features.csv), con la preparación de [`starter/preparacion_taxis.py`](./starter/preparacion_taxis.py). Ya trae una función `evaluar` que corre una validación cruzada con el esquema que le pases y guarda el error de cada pliegue. Los 4 `TODO` son tres esquemas de validación y dos métricas. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1):** con una sola división, el gradient boosting dio 1.2754 y el bosque 1.3016. Con 5 pliegues al azar, ¿esperas que los cinco errores del gradient boosting sean parecidos entre sí? ¿Cuánto esperas que varíen?

Esperaría diferencias de algunos centavos si las distribuciones son parecidas, mayores si un pliegue concentra viajes inusuales.

**Respuesta 2 (TODO 2):** en la validación temporal, cada pliegue entrena con los viajes anteriores y valida con los siguientes. ¿Esperas un error mayor o menor que con pliegues al azar? ¿Por qué?

En el esquema temporal los primeros modelos tienen menos historia; una estacionalidad o un cambio tarifario también puede aumentar el MAE.

**Respuesta 3 (TODO 3):** en la validación por zona, ninguna zona de origen aparece a la vez en entrenamiento y en validación. ¿Qué pliegue crees que va a tener el peor error?

La mayor dificultad esperada es una zona cuyo patrón de rutas tenga poca representación en las restantes. Comprobaría cada pliegue por separado.

**Respuesta 4 (TODO 4):** la app muestra una tarifa estimada antes del viaje, y el pasajero reclama si la real sale más de 20% por encima. ¿Qué métrica dice mejor cuántos reclamos va a haber: el MAE, el RMSE, o el porcentaje de viajes subestimados en más de 20%?

El porcentaje de viajes cuyo cobro supera 1,2 veces la estimación mide directamente la exposición al reclamo: 4,37 %. El MAE fue 1,2754 y el RMSE 1,9213.

**Lo que confirmó la tabla, esquema por esquema:**

| Validación | Media MAE | Desviación | Peor pliegue (MAE) |
|---|---:|---:|---|
| Boosting aleatoria | 1,2288 | 0,0361 | 1 (1,28) |
| Bosque aleatoria | 1,2880 | 0,0291 | 4 (1,34) |
| Boosting temporal | 1,3099 | 0,0693 | 1 (1,40) |
| Boosting por zona | 2,2996 | 2,0648 | 5 (6,43) |

## Durante los ConcepTests

**ConcepTest 1. Tu voto, antes de discutir en pareja** (A, B, C o D):

Pendiente de la votación individual en clase. Las opciones A–D no están en el enunciado.

**Tu razonamiento:**

Pendiente del enunciado y de la opción elegida en clase.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Pendiente de discusión en pareja.

**ConcepTest 2. Tu voto, antes de discutir en pareja** (A, B, C o D):

Pendiente de la votación individual en clase. Las opciones A–D no están en el enunciado.

**Tu razonamiento:**

Pendiente del enunciado y de la opción elegida en clase.

## Ejercicio 2: el 95% que no detecta nada

Solo o en pareja. Notebook: [`starter/ejercicio2_fraude_y_umbral.ipynb`](./starter/ejercicio2_fraude_y_umbral.ipynb), sobre [`starter/pagos_taxi.csv`](./starter/pagos_taxi.csv): 6000 pagos de la app de taxis, de los que unos 300 resultaron fraudulentos. Mismo esqueleto del Ejercicio 1, con un problema de clasificación. Los pasos 1 a 3 tienen `TODO`; los pasos 4 y 5 solo tienen la comprobación. Complétalos hasta que todas digan `OK`.

**Respuesta 1:** ¿qué accuracy tiene la línea base que nunca predice fraude? ¿Y qué recall?

La base acertó 95,08 % y tuvo recall cero. Su precisión positiva se informa como cero por convención al no emitir alertas.

**Respuesta 2:** ¿cuánto mejora la accuracy del gradient boosting sobre la línea base, y cuánto mejora el recall? ¿Cuál de los dos números describe mejor lo que gana la empresa?

Boosting pasó a 97,12 % de exactitud (+2,04 puntos) y 46,10 % de recall (+46,10 puntos). El recall cuantifica cuántos fraudes adicionales se detectan antes de descontar costos de revisión.

**Respuesta 3:** con el umbral 0.5, ¿cuántos fraudes deja pasar el gradient boosting? ¿Qué umbral eligió el paso 5, y cuántos fraudes y falsas alarmas tiene con ese umbral?

A 0,50 dejó pasar 159 fraudes y produjo 14 falsas alarmas. El mínimo entre seis umbrales fue 0,10, con 122 omisiones y 222 falsas alarmas: USD 5.546.

**Si terminas antes:** si la revisión manual de una falsa alarma costara 20 dólares en vez de 3, ¿el umbral elegido sube o baja? Cambia la constante y comprueba.

Con USD 20 por falsa alarma, el óptimo entre los umbrales probados sube a 0,50. El costo es USD 6.640 frente a USD 9.320 con 0,10.

## Ejercicio 3: la validación y la métrica de tu proyecto

Usa tu `pipeline_proyecto.py` y el modelo final de la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: `validacion_proyecto.ipynb`

Un notebook, al lado de tu `pipeline_proyecto.py`, que evalúe tu modelo final (y el segundo mejor) con validación cruzada, con dos esquemas: el que corresponde a tus datos (temporal si predices el futuro, por grupo si la misma entidad aparece muchas veces, estratificado si clasificas una clase poco frecuente) y uno al azar, para comparar. El notebook guarda una tabla con el promedio, la desviación y cada pliegue.

### Entregable 2: la métrica del negocio

Escribe qué error es más caro en tu proyecto (sobreestimar o subestimar, un falso positivo o un falso negativo) y cuánto, aunque sea aproximado. Calcula en el mismo notebook una métrica que refleje ese costo, además de la métrica que venías usando.

### Entregable 3: respuestas

**¿Qué esquema de validación corresponde a tu proyecto, y por qué?**

GroupKFold por publicación preserva la lista completa de candidatos. Se reserva 2025 y se compara con cinco pliegues aleatorios solo en desarrollo. [Notebook del proyecto aplicado](../proyecto_aplicado/modelado/validacion_proyecto.ipynb)

**¿Cambió la conclusión entre el esquema al azar y el tuyo? Muestra los números.**

En la muestra funcional gana el bosque limitado con ambos esquemas. AP media del limitado/libre: 0,2342/0,2200 al azar y 0,2472/0,2279 por publicación.

**¿La diferencia entre tu modelo final y el segundo es mayor que la variación entre pliegues? ¿Sigues eligiendo el mismo?**

La diferencia agrupada es 0,0193 y la desviación del limitado 0,0179. Es una diferencia del mismo orden que la variación. Mantendría el limitado para el ensayo y exigiría datos completos para elegir en producción.

**¿Qué métrica del negocio elegiste, y qué dice que no decía la anterior?**

El ranking limitado alcanzó precisión@3 de 0,2558 en el ensayo agrupado. Con USD 20 por omisión y USD 2 por falsa alerta, el umbral 0,0741 minimizó el costo sobre las propias predicciones fuera de pliegue (USD 11.976). Es un costo de selección, sujeto a optimismo y a los supuestos del grupo.

## Antes de la próxima sesión

**Lectura:** ["MLOps: Batch vs Online ML Systems"](https://medium.com/mlops-republic/mlops-batch-vs-online-ml-system-cbacee834837), MLOps Republic.

La app de taxis usa dos modelos: uno estima la tarifa antes de pedir el viaje, otro decide si un pago es fraude. ¿Alguno de los dos se podría calcular una vez por noche para todos los casos posibles? ¿Cuál tiene que responder en el momento, y en cuánto tiempo?

Las reservas conocidas pueden puntuarse por la noche. Una ruta espontánea o un cobro que se quiere bloquear exige inferencia durante la interacción; la latencia admisible debe acordarse con la aplicación.
