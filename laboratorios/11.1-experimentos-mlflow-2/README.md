# 11.1 Experimentos con MLflow II: redes neuronales, LLM y ajuste

> Objetivo: entrenar una red neuronal, buscar hiperparámetros de forma ordenada y decidir cuándo un LLM vale su costo.

**Lectura previa:** ["TabArena: A Living Benchmark for Machine Learning on Tabular Data"](https://arxiv.org/abs/2506.16791), Erickson y otros, NeurIPS 2025. Lee las secciones 1 y 3.

**Referencias:**

- [Neural network models, supervised (scikit-learn)](https://scikit-learn.org/stable/modules/neural_networks_supervised.html)
- [Optuna, tutorial](https://optuna.readthedocs.io/en/stable/tutorial/index.html)

## Contexto

### Descenso de gradiente

Una red aprende en pasos: predice, mide el error, y mueve cada peso un poco en la dirección que lo baja. La tasa de aprendizaje es el tamaño del paso.

| Tasa | Qué pasa |
|---|---|
| Muy baja | El error baja lento y el entrenamiento termina antes de llegar |
| Adecuada | El error baja rápido y se estabiliza |
| Muy alta | Cada paso se pasa de largo y el error crece |

### Red neuronal en datos tabulares

Funciona, pero pide más: columnas estandarizadas, más tiempo y más configuración. En tablas, el gradient boosting sigue siendo un punto de partida difícil de superar por su costo. La red es la mejor opción con texto, imagen y audio.

La parada temprana separa una parte del entrenamiento y se detiene cuando el error ahí deja de bajar.

### Modelos fundacionales para tablas

TabPFN y otros modelos parecidos llegan entrenados con millones de tablas artificiales. Reciben tus filas como ejemplos y predicen sin ajuste. En tablas pequeñas ya superan al boosting en los rankings públicos. Piden GPU para responder rápido, son más lentos por predicción y algunos no permiten uso comercial. Son un candidato más: se miden con los mismos pliegues.

### Hiperparámetros

| Método | Cómo busca | Cuándo |
|---|---|---|
| Cuadrícula | Prueba todas las combinaciones | Uno o dos hiperparámetros |
| Aleatoria | Toma combinaciones al azar | Muchos hiperparámetros, intentos en paralelo |
| Optuna | Usa los intentos anteriores para proponer el siguiente | Cada intento es caro |

La tasa de aprendizaje se busca en escala logarítmica. La búsqueda se mide con validación cruzada, nunca con la prueba. Y la mejora se compara con la desviación entre pliegues: si es menor, no hay evidencia de que la nueva configuración sea mejor.

En MLflow, la búsqueda es una corrida y cada intento es una corrida anidada.

### LLM

Un LLM estima sin entrenar nada, con pocos ejemplos en el prompt. Se paga por token en cada predicción, tarda más y su respuesta puede cambiar cuando el proveedor cambia el modelo. Si cada caso se estima en el momento en que llega, no se pueden juntar varios en un prompt: cada pedido repite las instrucciones y los ejemplos, y se pagan todos esos tokens cada vez. Conviene cuando la entrada es texto libre o cuando casi no hay datos.

### Prompt, RAG y fine-tuning

| Opción | Qué haces | Cuándo |
|---|---|---|
| Prompt | Escribes instrucciones y unos ejemplos | Siempre es el primer intento |
| RAG | Buscas en tus documentos y pegas lo que encontraste en el prompt | La respuesta está en documentos que cambian |
| Fine-tuning | Entrenas el modelo con cientos de ejemplos | Necesitas una forma de responder que el prompt no logra |

La temperatura controla cuánto varía la respuesta. En 0 casi siempre responde lo mismo, y eso no la hace verdadera.

## Preparación

El servidor de MLflow es el mismo de la clase 10.2. Para la parte del LLM necesitas acceso a un chat, el que uses.

## Ejercicio 1: red, ajuste y LLM con las tarifas

**Notebook:** [`ejercicio1_red_ajuste_y_llm.ipynb`](./starter/ejercicio1_red_ajuste_y_llm.ipynb).

1. Programa el descenso de gradiente y prueba tres tasas (`TODO 1`).
2. Entrena la red, con y sin parada temprana (`TODO 2`). Cuenta cuántos números aprendió.
3. Haz una búsqueda aleatoria con corridas anidadas (`TODO 3`).
4. Repite la búsqueda con Optuna (`TODO 4`) y revisa qué hiperparámetro importa más.
5. Estima 20 viajes con un LLM y calcula su costo al mes (`TODO 5`). La app cotiza cada viaje en el momento, así que cada viaje es un pedido con las instrucciones y los 30 ejemplos.

## Ejercicio 2: red neuronal y LLM

**Notebook:** [`ejercicio2_red_y_llm.ipynb`](./starter/ejercicio2_red_y_llm.ipynb), con los alquileres de la clase 10.2.

1. Entrena una red con parada temprana.
2. Cuenta los números que aprendió.
3. Escribe el prompt con 25 ejemplos y 15 departamentos.
4. Compara el boosting, la red y el LLM en los mismos 15.
5. Calcula el costo mensual del LLM. El portal estima cada departamento cuando se publica: un pedido por departamento, con los 25 ejemplos.

## Ejercicio 3: ajuste de hiperparámetros

**Notebook:** [`ejercicio3_hiperparametros.ipynb`](./starter/ejercicio3_hiperparametros.ipynb).

1. Mide la configuración por defecto con validación cruzada temporal.
2. Haz una búsqueda aleatoria de 12 intentos.
3. Repítela con Optuna.
4. Mide la mejor configuración una sola vez en validación.
5. Decide si la mejora supera la desviación entre pliegues.

La última celda de los ejercicios 2 y 3 dice `OK` o `revisa` por cada paso.

## Preguntas

**1.** Entrenas una red neuronal y el error de entrenamiento va subiendo: 12, 30, 95, 410. ¿Qué cambias primero y por qué?

- A) Agrego dropout, porque la red está memorizando y hay que regularizarla.
- B) Aumento las épocas, porque la red todavía no tuvo tiempo de aprender y el error va a bajar.
- C) Bajo la tasa de aprendizaje, porque cada paso es tan grande que salta el mínimo y cae más lejos.
- D) Agrego capas, porque una red pequeña no puede representar la relación entre los datos.

<details><summary>Respuesta</summary>

**C.** Si la red memorizara, el error de entrenamiento bajaría. Más épocas con la misma tasa lo alejan todavía más. Las capas no cambian el tamaño del paso.

</details>

**2.** El error de entrenamiento de una red baja en cada época: 30, 22, 15, 9, 5. El de validación es 31, 24, 21, 25, 32. ¿Con qué versión de la red te quedas?

- A) Con la de la primera época, porque los dos errores son los más parecidos.
- B) Con la de la tercera época, porque tiene el menor error con datos que no vio.
- C) Con ninguna, porque hay que entrenar más épocas hasta que los dos errores sean iguales.
- D) Con la de la quinta época, porque su error de entrenamiento es el más bajo de todos.

<details><summary>Respuesta</summary>

**B.** La validación llega a su mínimo en 21. Desde la cuarta época la red mejora solo en lo que ya vio. Detenerse ahí se llama parada temprana. Con más épocas, la distancia entre los dos errores seguiría creciendo.

</details>

**3.** Una búsqueda de 200 configuraciones baja el MAE de 5.10 a 5.06. Entre un pliegue y otro, el MAE del mismo modelo varía unos 0.30. La nueva configuración tarda el triple en entrenar. ¿Qué haces?

- A) Uso la nueva: después de 200 intentos, la ganadora es la mejor configuración posible.
- B) Uso la nueva solo si vuelve a ganar cuando la mido con los mismos pliegues.
- C) Repito la búsqueda con 2000 intentos, porque 200 no alcanzan para encontrar una mejora clara.
- D) Me quedo con la anterior: 0.04 es mucho menos que la variación normal, y la nueva cuesta más.

<details><summary>Respuesta</summary>

**D.** Entre 200 intentos, alguno sale un poco mejor por azar. Medirla con los mismos pliegues repite la misma suerte. En la clase 11.2 esta comparación se hace con una prueba estadística.

</details>

**4.** Una empresa quiere que un LLM responda preguntas de sus empleados sobre las políticas internas. Son 300 páginas que cambian cada mes. En la prueba, el LLM responde con seguridad cosas que no están en las políticas. ¿Qué conviene hacer?

- A) Buscar los párrafos relacionados con cada pregunta, dárselos en el prompt y pedir que los cite.
- B) Ajustar el LLM con las 300 páginas mediante fine-tuning, para que las políticas queden guardadas en el modelo.
- C) Bajar la temperatura a 0, para que el modelo deje de inventar y responda solo con información verdadera.
- D) Usar un LLM más grande, porque uno con más parámetros ya conoce las políticas de las empresas.

<details><summary>Respuesta</summary>

**A.** Ese diseño se llama RAG. Cuando cambia una política, se cambia el documento. Con fine-tuning habría que entrenar cada mes y no hay forma de saber de dónde salió una respuesta. La temperatura en 0 hace que repita casi siempre lo mismo, aunque esté mal.

</details>

**5.** Un LLM y un gradient boosting estiman la demora de un envío con el mismo error. La empresa tiene 2 millones de envíos al mes, todos en una tabla. El LLM cuesta 0.002 dólares por predicción y tarda 1 segundo. ¿Qué eliges?

- A) Los dos: al promediar las respuestas, el error baja y el costo se reparte.
- B) El LLM: entiende el contexto de cada envío, así que su error va a bajar con el tiempo.
- C) El LLM: con el mismo error, ahorra el trabajo de entrenar y mantener un modelo propio.
- D) El boosting: con el mismo error, el LLM agrega 4000 dólares al mes y es más lento.

<details><summary>Respuesta</summary>

**D.** 2 000 000 × 0.002 = 4000 dólares al mes. Cuando el error es igual, deciden el costo, la latencia y quién controla los cambios de versión. El LLM no aprende de los envíos por sí solo.

</details>

**6.** Un equipo busca la tasa de aprendizaje entre 0.0001 y 0.1. Optuna prueba 100 valores con distribución uniforme. Al revisar, solo 1 de los 100 es menor que 0.001. ¿Qué cambio conviene?

- A) Fijar la tasa en el promedio de los 100 valores, porque es el centro de la búsqueda.
- B) Buscar en escala logarítmica, para que cada orden de magnitud reciba los mismos intentos.
- C) Buscar solo entre 0.01 y 0.1, porque ahí cayó la mayoría de los intentos.
- D) Aumentar a 1000 los intentos, para que haya más valores menores que 0.001.

<details><summary>Respuesta</summary>

**B.** De 0.0001 a 0.001 hay menos del 1% del rango, así que una búsqueda uniforme casi no lo visita. En la tasa de aprendizaje importa multiplicar por 10, no sumar. Mil intentos lo compensan pagando diez veces más.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada, y el archivo `respuestas_alquileres.txt`. Escribe en el notebook qué LLM usaste y la fecha.
