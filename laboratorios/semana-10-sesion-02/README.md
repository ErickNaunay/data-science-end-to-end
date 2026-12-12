# Semana 10, Sesión 2: Entrenamiento y comparación de modelos II: ¿ensamblaje, red neuronal simple o un LLM?

> Objetivo de la sesión: comparar, sobre el problema de tu proyecto, un modelo de ensamblaje, una red neuronal simple entrenada con una librería de alto nivel y un LLM usado vía prompting, y decidir cuál conviene según desempeño, costo y explicabilidad.

**Lectura previa de esta sesión:** ["Machine Learning vs LLM: Differences, Applications & Impact"](https://www.neuralconcept.com/post/ml-vs-llm-key-differences-applications-engineering-impact), Neural Concept.

**Referencia de esta sesión:** [Neural network models, supervised (documentación oficial de scikit-learn)](https://scikit-learn.org/stable/modules/neural_networks_supervised.html).

## Requisitos antes de esta sesión

- Nada nuevo que instalar: la red neuronal es `MLPRegressor`, de scikit-learn.
- Acceso a un LLM de chat (ChatGPT, Claude, Gemini u otro; la versión gratuita alcanza), para el Ejercicio 2.
- La tabla de resultados de tu proyecto de la sesión pasada, y tu `pipeline_proyecto.py`.

Como la sesión pasada, los laboratorios son notebooks que importan la preparación de un script (`preparacion_taxis.py` en los Ejercicios 1 y 2, tu `pipeline_proyecto.py` en el 3).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿para qué tipo de datos y de problema conviene el aprendizaje automático clásico, y para cuál un LLM?**

Para predecir una magnitud a partir de una tabla etiquetada, un modelo supervisado permite medir el error directamente. Un LLM es adecuado cuando la tarea necesita interpretar o producir lenguaje. [Lectura](https://www.neuralconcept.com/post/ml-vs-llm-key-differences-applications-engineering-impact)

**El artículo compara las dos opciones en datos, costo y explicabilidad. ¿Cuál de esas tres diferencias pesa más para tu proyecto?**

En GrantMatch pesan las entradas disponibles y su cobertura. Se podría aprovechar texto para evaluar afinidad, pero aquí el contrato usa metadatos disponibles al incorporar la publicación.

## Pregunta de apertura

Para estimar la tarifa de un viaje, podrías entrenar un ensamblaje, entrenar una red neuronal o escribirle a un LLM los datos del viaje y pedirle un número. ¿Qué tendrías que medir de cada opción, además del error, para decidir cuál usar en la app de taxis?

Compararía latencia p95, dispersión ante una petición repetida, costo de inferencia al volumen esperado y capacidad de justificar un cobro.

## Ejercicio 1: una red neuronal frente al ensamblaje

Notebook: [`starter/ejercicio1_red_neuronal.ipynb`](./starter/ejercicio1_red_neuronal.ipynb), sobre [`starter/viajes_features.csv`](./starter/viajes_features.csv). Ya entrena el gradient boosting de la sesión pasada con la misma preparación y la misma división, importadas de [`starter/preparacion_taxis.py`](./starter/preparacion_taxis.py). Los 3 `TODO` son la red neuronal, cuántos parámetros aprendió y qué columnas usa más el ensamblaje. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1):** sin resolver, la red sale peor que el ensamblaje y aparece una advertencia `ConvergenceWarning`. ¿Qué crees que significa? ¿Qué esperas al dejarla entrenar hasta 1000 iteraciones?

La advertencia de la ejecución inicial indica que se agotaron 200 iteraciones antes de satisfacer el criterio de convergencia. Permitir más iteraciones puede reducir el error de optimización. El MAE de prueba bajó de 1,6854 a 1,1695.

**Respuesta 2 (TODO 2):** una capa oculta de 64 neuronas recibe las 25 columnas preparadas y entrega una tarifa. ¿Cuántos números tiene que aprender?

Hay 25 × 64 + 64 pesos y sesgos en la capa oculta y 64 + 1 en la salida, en total 1.729.

**Respuesta 3 (TODO 3):** ¿qué columna esperas que el ensamblaje use más? Si la app le muestra al conductor por qué la tarifa estimada es 70 dólares, ¿cuál de los dos modelos te permite responder?

Espero que domine la distancia. Para explicar una cotización concreta revisaría la ruta y el indicador de tarifa fija. La importancia global del bosque o boosting no demuestra por sí sola la causa de una predicción individual.

**Lo que confirmó la salida, TODO por TODO:**

En 595 viajes, boosting obtuvo MAE 1,2754 en 0,21 s de ajuste y la red 1,1695 en 2,65 s (692 iteraciones). Las tres mayores importancias fueron distancia (0,9824), tarifa fija (0,0120) y hora pico (0,0028).

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Pendiente de la votación individual en clase. Las opciones A–D no están en el enunciado.

**Tu razonamiento:**

Pendiente del enunciado y de la opción elegida en clase.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Pendiente de discusión en pareja.

## Ejercicio 2: tres soluciones sobre los mismos 20 viajes

Solo o en pareja. Notebook: [`starter/ejercicio2_tres_soluciones.ipynb`](./starter/ejercicio2_tres_soluciones.ipynb), sobre el mismo `viajes_features.csv`. Los pasos 1 a 3 tienen `TODO`; los pasos 4 y 5 solo tienen la comprobación.

1. Completa los `TODO` 1 a 3 y corre las celdas hasta la que escribe `prompt_llm.txt`: 30 viajes con su tarifa como ejemplos y 20 viajes sin tarifa.
2. Copia `prompt_llm.txt` completo en un LLM de chat. Guarda los 20 números que responda, uno por línea, en `respuestas_llm.txt`, en la carpeta `starter`.
3. Completa los pasos 4 y 5 y corre sus celdas y la de la comprobación hasta que todas digan `OK`. Los modelos ya están entrenados en el kernel: no hace falta volver a correr las celdas de arriba. Para el paso 5, busca el precio por millón de tokens de entrada del modelo que usaste en la página de precios de su proveedor.

**Respuesta 1:** ¿qué LLM usaste? Completa la tabla con los números de tu corrida.

| | Error en los 20 viajes | Costo de entrenar | Costo de 10 000 viajes al mes | ¿Puedes explicar una predicción? |
|---|---|---|---|---|
| Gradient boosting | USD 0,896 | 0,21 s de tiempo de pared local | Cómputo local, sin precio imputado | Importancias y recorrido de árboles |
| Red neuronal | USD 0,964 | 2,94 s de tiempo de pared local | Cómputo local, sin precio imputado | Requiere análisis adicional |
| GPT-6.2 Astra | USD 1,048 en la primera conversación | Sin ajuste local | USD 2,902 de entrada estimada | La cifra aislada no identifica una regla estable |

**Respuesta 2:** corre el mismo prompt otra vez, en una conversación nueva. ¿Te dio los mismos 20 números? ¿Qué problema le trae eso a una app que le cobra al pasajero?

En dos conversaciones independientes del mismo modelo cambiaron 17 de 20 cotizaciones. El segundo MAE fue USD 3,8185. El cálculo mensual supone 2.902 caracteres por prompt, un token cada cuatro caracteres y 500 prompts. A USD 8 por millón de tokens de entrada son USD 2,902, sin salida ni caché. Precio consultado el 12 de diciembre de 2026. [Ficha oficial de GPT-6.2 Astra](https://developers.openai.com/api/docs/models/gpt-6.2-astra)

**Respuesta 3:** busca en tus 20 respuestas la peor predicción del LLM. ¿Qué tiene de particular ese viaje? ¿Lo habría aprendido el ensamblaje con las 2380 filas de entrenamiento?

El peor caso de la primera respuesta fue un trayecto de JFK a JFK de 1,01 km: USD 8,25 frente a USD 11,46, error de USD 3,21. La segunda conversación lo valoró en USD 70. La regla fija solo une JFK con Manhattan. El ensamblaje cuenta con ese indicador y muchos más ejemplos de entrenamiento.

**Si terminas antes:** el error en los 20 viajes de muestra no es el mismo que en los 595 de prueba. ¿Por qué no se mide el LLM sobre los 595, y qué tan confiable es una comparación sobre 20?

La evaluación manual de 595 viajes exigiría más consultas y revisar formatos y costos. Veinte viajes permiten comparar las tres opciones caso por caso pero resultan sensibles a un solo error grande, como ocurrió con JFK–JFK.

## Ejercicio 3: ¿qué solución conviene para tu proyecto?

Usa tu pipeline y la tabla de resultados de la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: `comparar_proyecto.ipynb`

Un notebook, al lado de tu `pipeline_proyecto.py`, que importe de ahí tu preparación y tu división, y entrene el mejor ensamblaje de la sesión pasada y una red neuronal simple (`MLPRegressor` o `MLPClassifier`), y registre para cada uno la métrica de prueba, los segundos de entrenamiento y, para la red, la cantidad de parámetros.

### Entregable 2: la prueba del LLM

Elige 10 filas de tu conjunto de prueba y escribe un prompt con algunas filas de entrenamiento como ejemplos, como el de `prompt_llm.txt`. Pásalo a un LLM y registra su métrica sobre esas 10 filas, junto con la de tus dos modelos sobre las mismas 10. Si tu problema no se puede plantear así (por ejemplo, porque cada predicción necesita una historia larga), explica por qué; eso también es una respuesta.

### Entregable 3: la decisión

Una tabla con las tres opciones (métrica, costo, explicabilidad) y un párrafo que diga cuál usarías en tu proyecto y por qué, con los números de tu tabla.

| Modelo | AP interna de la muestra | AP en los mismos 10 pares | Ajuste local | Explicación |
|---|---:|---:|---:|---|
| Bosque limitado | 0,2731 | 0,8611 | 0,156 s | Separaciones por metadatos |
| MLP | 0,2585 | 0,8750 | 0,741 s | 449 parámetros |
| LLM | Pendiente | Pendiente | Sin ajuste local | Requiere permiso para compartir los pares |

Para el ensayo funcional elegiría el bosque limitado por su AP en toda la validación interna. Los diez ejemplos contienen cuatro positivos y cambian el orden de los modelos; no sustentan una elección operativa. [Comparación del proyecto](../proyecto_aplicado/modelado/comparar_proyecto.ipynb)

## Antes de la próxima sesión

**Lectura:** ["Version Controlling in Practice: Data, ML Model, and Code"](https://towardsdatascience.com/version-controlling-in-practice-data-ml-model-and-code-e13c518067dc/), Towards Data Science.

Dos compañeros reportan errores distintos para "el mismo" gradient boosting sobre los mismos datos de taxis. ¿Qué tendrías que saber de cada corrida para descubrir por qué no coinciden?

Registraría huella de datos, partición, semillas, variables, preprocesamiento, hiperparámetros, entorno y la versión del código.
