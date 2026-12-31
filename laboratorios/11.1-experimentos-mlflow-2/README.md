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

**1.** El error de entrenamiento de una red sube en cada vuelta hasta dar números enormes. ¿Qué cambias primero?

- A) El número de capas, porque la red es muy pequeña.
- B) El número de vueltas, porque falta entrenamiento.
- C) La tasa de aprendizaje, porque los pasos son muy grandes.
- D) La semilla, porque la inicialización fue mala.

<details><summary>Respuesta</summary>

**C.** Con una tasa muy alta cada paso cruza el mínimo y cae más lejos. Más vueltas lo empeoran.

</details>

**2.** Una búsqueda de 200 intentos baja el MAE de 5.10 a 5.06. La desviación entre pliegues es 0.30. ¿Qué concluyes?

- A) Que no hay evidencia de mejora y la opción simple sirve.
- B) Que hay que usar la nueva configuración, porque ganó.
- C) Que la búsqueda debió tener 2000 intentos.
- D) Que los datos están mal divididos entre los pliegues.

<details><summary>Respuesta</summary>

**A.** Con 200 intentos, alguno sale un poco mejor por azar. La clase 11.2 lo mide con una prueba estadística.

</details>

**3.** Vas a buscar la tasa de aprendizaje entre 0.0001 y 0.1 con valores uniformes. ¿Qué problema tiene?

- A) Que la búsqueda va a repetir muchas veces el mismo valor.
- B) Que casi todos los valores van a ser mayores que 0.01 y muy pocos menores.
- C) Que Optuna no acepta valores menores a 0.001.
- D) Que el modelo va a converger en todos los intentos.

<details><summary>Respuesta</summary>

**B.** El 90% del rango uniforme queda entre 0.01 y 0.1. En escala logarítmica, cada orden de magnitud recibe los mismos intentos.

</details>

**4.** Una empresa clasifica 40 reclamos al mes escritos en texto libre y no tiene ejemplos etiquetados. ¿Con qué empiezas?

- A) Con una red neuronal entrenada desde cero con los 40 reclamos.
- B) Con un gradient boosting sobre el largo de cada texto.
- C) Con una búsqueda de hiperparámetros en Optuna.
- D) Con un LLM y un prompt, porque son pocos casos y no hay datos.

<details><summary>Respuesta</summary>

**D.** El costo por predicción casi no importa con 40 casos. Entrenar un modelo propio pide cientos de ejemplos etiquetados.

</details>

**5.** Un LLM y un gradient boosting tienen el mismo error al estimar la demora de 2 millones de envíos al mes. Los datos son una tabla. ¿Cuál eliges?

- A) El boosting: cuesta casi cero por predicción y responde en milisegundos.
- B) El LLM, porque no hay que mantener un modelo.
- C) El LLM, porque entiende mejor el contexto del envío.
- D) Los dos, y se promedian las respuestas de cada envío.

<details><summary>Respuesta</summary>

**A.** Con el mismo error deciden el costo, la latencia y el control sobre la versión del modelo.

</details>

**6.** En MLflow hay 300 corridas sueltas de cinco búsquedas distintas. ¿Cómo lo ordenas la próxima vez?

- A) Con un experimento nuevo por cada configuración.
- B) Borrando las corridas que no ganaron.
- C) Con una corrida por búsqueda y los intentos anidados dentro.
- D) Con el nombre del ganador en el título del notebook.

<details><summary>Respuesta</summary>

**C.** Las corridas que perdieron también son información: dicen qué ya se probó.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada, y el archivo `respuestas_alquileres.txt`. Escribe en el notebook qué LLM usaste y la fecha.
