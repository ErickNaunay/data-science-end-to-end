# 11.1 Experimentos con MLflow II: redes neuronales, LLM y ajuste

> Objetivo: entrenar una red neuronal, buscar hiperparámetros de forma ordenada y decidir cuándo un LLM vale su costo.

**Lectura previa:** ["TabArena: A Living Benchmark for Machine Learning on Tabular Data"](https://arxiv.org/abs/2506.16791), Erickson y otros, NeurIPS 2025. Lee las secciones 1 y 3.

**Referencias:**

- [Neural network models, supervised (scikit-learn)](https://scikit-learn.org/stable/modules/neural_networks_supervised.html)
- [Optuna, tutorial](https://optuna.readthedocs.io/en/stable/tutorial/index.html)

## Contexto

### Descenso de gradiente

Una red neuronal aprende de a poco. Predice, mide cuánto se equivocó y corrige un poco cada uno de sus números, llamados pesos, para equivocarse menos. Después repite. La tasa de aprendizaje dice qué tan grande es cada corrección. Una época es una pasada por todos los datos.

```
neurona    = Σ (peso × entrada) + sesgo
ReLU       = máx(0, neurona)
peso nuevo = peso − tasa × gradiente
```

El gradiente dice hacia dónde sube el error, por eso se resta. ReLU convierte en 0 lo negativo: sin una función así, toda la red sería una regresión lineal. Para estimar un número, el error que se reduce es el cuadrático medio. Para clasificar, es la entropía cruzada, que castiga mucho estar seguro y equivocarse.

| Tasa | Qué pasa |
|---|---|
| Muy baja | El error baja muy lento y el entrenamiento termina antes de tiempo |
| Adecuada | El error baja rápido y se estabiliza |
| Muy alta | Cada corrección se pasa y el error crece |

### Red neuronal en datos tabulares

Una red funciona con tablas, pero da más trabajo: hay que escalar las columnas, tarda más y tiene más cosas que configurar. Con tablas, el gradient boosting suele acertar lo mismo y cuesta menos. Las redes son la mejor opción con texto, imágenes y audio.

La parada temprana sirve para que la red no memorice. Separa una parte de los datos, mide el error ahí después de cada época y se detiene cuando deja de bajar.

### Modelos fundacionales para tablas

TabPFN y otros modelos parecidos ya vienen entrenados con millones de tablas artificiales. Les das tus filas como ejemplo y predicen, sin que los tengas que entrenar. En tablas pequeñas ya le ganan al boosting en las comparaciones públicas. A cambio, necesitan una GPU para responder rápido, y algunos no se pueden usar en un producto que se vende. Trátalos como un modelo más y mídelos con los mismos datos que a los otros.

### Hiperparámetros

| Método | Cómo busca | Cuándo |
|---|---|---|
| Cuadrícula | Prueba todas las combinaciones | Uno o dos hiperparámetros |
| Aleatoria | Toma combinaciones al azar | Muchos hiperparámetros, intentos en paralelo |
| Optuna | Usa los intentos anteriores para proponer el siguiente | Cada intento es caro |

Un hiperparámetro es algo que decides tú antes de entrenar, como la profundidad de un árbol o la tasa de aprendizaje.

La tasa de aprendizaje se busca en escala logarítmica, para probar tantos valores entre 0.001 y 0.01 como entre 0.01 y 0.1. Cada intento se mide con validación cruzada, nunca con la prueba. Al final, mira cuánto cambia el error de un pliegue a otro. Si la mejora es más pequeña que eso, puede ser casualidad.

En MLflow, la búsqueda es una corrida y cada intento queda guardado dentro de ella, como una corrida anidada.

### LLM

A un LLM le puedes pedir una estimación sin entrenar nada: le escribes las instrucciones y unos ejemplos en el prompt. Pagas por cada token, que es más o menos un pedazo de palabra, en cada predicción: `costo = peticiones × tokens por petición × precio por token`. Además tarda más, y su respuesta puede cambiar si el proveedor cambia el modelo. Si estimas cada caso cuando llega, en cada pedido vuelves a mandar las instrucciones y los ejemplos, y los vuelves a pagar. Conviene cuando la entrada es texto libre o cuando casi no tienes datos.

### Prompt, RAG y fine-tuning

| Opción | Qué haces | Cuándo |
|---|---|---|
| Prompt | Escribes instrucciones y unos ejemplos | Siempre es el primer intento |
| RAG | Buscas en tus documentos y pegas lo que encontraste en el prompt | La respuesta está en documentos que cambian |
| Fine-tuning | Entrenas el modelo con cientos de ejemplos | Necesitas una forma de responder que el prompt no logra |

La temperatura controla cuánto cambia la respuesta de una vez a otra. En 0 casi siempre responde lo mismo, pero puede ser siempre lo mismo y estar mal.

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

**1.** Entrenas una red neuronal. En cada vuelta el error debería bajar, pero sube: 12, 30, 95, 410. ¿Qué cambias primero?

- A) La dejo entrenar más tiempo, porque todavía no aprende.
- B) Le pongo límites, porque está memorizando.
- C) Bajo la tasa de aprendizaje, porque los pasos son muy grandes.
- D) Le agrego capas, porque la red es muy pequeña para estos datos.

<details><summary>Respuesta</summary>

**C.** La tasa de aprendizaje dice qué tan grande es cada corrección. Si es muy grande, la red se pasa del punto que busca y cae más lejos en cada vuelta. Más tiempo lo empeora. Si estuviera memorizando, el error de entrenamiento bajaría.

</details>

**2.** Entrenas una red y mides el error después de cada época, que es una pasada por todos los datos. En entrenamiento baja siempre: 30, 22, 15, 9, 5. En validación es 31, 24, 21, 25, 32. ¿En qué época debiste parar?

- A) En la quinta, porque ahí está el error de entrenamiento más bajo.
- B) En ninguna. Hay que seguir hasta que los dos errores sean iguales.
- C) En la primera, porque ahí los dos errores son casi iguales.
- D) En la tercera, porque después el error de validación empieza a subir.

<details><summary>Respuesta</summary>

**D.** Desde la cuarta época la red mejora solo con los datos que ya vio: está memorizando. Parar en ese momento se llama parada temprana. Si sigues, los dos errores se separan más.

</details>

**3.** Pruebas 200 configuraciones de un modelo y el error baja de 5.10 a 5.06. Pero el error del mismo modelo cambia en unos 0.30 según con qué parte de los datos lo midas. La nueva configuración tarda el triple en entrenar. ¿Cambias?

- A) No, porque una mejora de 0.04 puede ser casualidad y la nueva cuesta más.
- B) Todavía no. Pruebo 2000 configuraciones para encontrar una mejora más clara.
- C) Sí, si vuelve a ganar cuando la mida otra vez con los mismos datos.
- D) Sí, porque ganó entre 200 y tiene que ser la mejor.

<details><summary>Respuesta</summary>

**A.** Si pruebas 200 veces, alguna sale un poco mejor por suerte. Medirla otra vez con los mismos datos repite la misma suerte. En la clase 11.2 esto se revisa con una prueba estadística.

</details>

**4.** Una empresa quiere que un LLM responda preguntas de sus empleados sobre las políticas internas. Son 300 páginas que cambian cada mes. En la prueba, el LLM responde con seguridad cosas que no están en las políticas. ¿Qué haces?

- A) Uso un LLM más grande, que ya conoce las políticas de las empresas.
- B) Busco los párrafos que hablan de cada pregunta y se los doy en el prompt.
- C) Bajo la temperatura a 0, para que el modelo deje de inventar.
- D) Entreno el LLM con las 300 páginas (fine-tuning), para que se aprenda las políticas.

<details><summary>Respuesta</summary>

**B.** Eso se llama RAG. También conviene pedirle que diga de qué párrafo sacó la respuesta. Cuando cambia una política, se cambia el documento. Con fine-tuning habría que entrenar cada mes y no hay forma de saber de dónde salió una respuesta. La temperatura en 0 hace que repita casi siempre lo mismo, aunque esté mal.

</details>

**5.** Una empresa quiere estimar la demora de 2 millones de envíos al mes. Sus datos están en una tabla. Un LLM y un gradient boosting se equivocan lo mismo. El LLM cuesta 0.002 dólares por envío y tarda 1 segundo en responder. ¿Cuál usas?

- A) Los dos, y promedio las respuestas de cada envío.
- B) El LLM, porque con el tiempo va a aprender de los envíos.
- C) El boosting, porque el LLM costaría 4000 dólares al mes.
- D) El LLM, porque no hay que entrenar ni mantener un modelo propio.

<details><summary>Respuesta</summary>

**C.** 2 000 000 × 0.002 = 4000 dólares al mes. Si los dos se equivocan lo mismo, deciden el costo y la velocidad. Un LLM no aprende solo de los envíos que le mandas.

</details>

**6.** Buscas la mejor tasa de aprendizaje entre 0.0001 y 0.1. Optuna prueba 100 valores al azar en ese rango. Al revisar, casi todos son mayores que 0.01 y solo uno es menor que 0.001. ¿Cómo haces para probar también los valores pequeños?

- A) Le pido que busque en escala logarítmica.
- B) Uso el promedio de los 100 valores.
- C) Dejo el rango entre 0.01 y 0.1, porque ahí cayó la mayoría.
- D) Le pido que pruebe 1000 valores en lugar de 100.

<details><summary>Respuesta</summary>

**A.** Entre 0.0001 y 0.001 hay menos del 1% del rango, así que al azar casi nunca cae ahí. En escala logarítmica se prueban tantos valores entre 0.0001 y 0.001 como entre 0.01 y 0.1. Con 1000 intentos también caen algunos, pero pagas diez veces más.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada, y el archivo `respuestas_alquileres.txt`. Escribe en el notebook qué LLM usaste y la fecha.
