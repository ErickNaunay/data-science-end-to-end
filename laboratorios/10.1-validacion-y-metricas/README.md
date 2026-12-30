# 10.1 Esquemas de validación y métricas de evaluación

> Objetivo: elegir el esquema de validación que imita el uso del modelo y la métrica que corresponde al costo de cada error.

**Lectura previa:** ["How (and why) to create a good validation set"](https://www.fast.ai/posts/2017-11-13-validation-sets.html), Rachel Thomas, fast.ai.

**Referencias:**

- [Tuning the decision threshold (scikit-learn)](https://scikit-learn.org/stable/modules/classification_threshold.html)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 6: Model Development and Offline Evaluation

## Contexto

Antes de entrenar varios modelos hay que decidir cómo se van a medir. Si la medición no se parece al uso, eliges el modelo equivocado con mucha seguridad.

### Esquema de validación

| Situación | Esquema | En scikit-learn |
|---|---|---|
| Los casos nuevos se parecen a los que ya tienes | Al azar | `KFold(shuffle=True)` |
| Hay que predecir el futuro | Temporal | `TimeSeriesSplit` |
| El modelo va a trabajar con clientes, zonas o equipos que nunca vio | Por grupo | `GroupKFold` |
| Los casos se parecen y la clase que importa es poco frecuente | Estratificado | `StratifiedKFold` |

El conjunto de prueba queda aparte de todo esto. Se usa una sola vez, al final.

### Métricas de regresión

El MAE es el error promedio en la unidad del target. El RMSE da más peso a los errores grandes. Repórtalos juntos: si el RMSE es mucho mayor, hay pocos casos con errores muy altos.

### Métricas de clasificación

Con 5% de fraudes, un modelo que siempre dice "no es fraude" acierta el 95%. La accuracy no lo delata.

| Métrica | Pregunta |
|---|---|
| Recall | De los fraudes, ¿cuántos detecté? |
| Precisión | De las alarmas, ¿cuántas eran fraude? |
| PR AUC | ¿Qué tan bien ordena, mirando solo la clase poco frecuente? |
| ROC AUC | ¿Qué tan seguido un fraude recibe más puntaje que un pago legítimo? |
| KS | ¿Cuál es la mayor separación entre los dos grupos? |

### Umbral

Se elige con el costo de cada error, sobre probabilidades de validación. Un modelo que ordena bien puede costar mucho con un umbral mal puesto.

### Calibración

Un modelo está calibrado si, de los casos a los que da 20%, cerca de 20 de cada 100 son positivos. Importa cuando la probabilidad se usa como número: un precio, un riesgo, un valor esperado. Entrenar con clases balanceadas mejora el recall y rompe la calibración. El Brier mide las dos cosas juntas, y más bajo es mejor.

## Ejercicio 1: tarifa y fraude

**Notebook:** [`ejercicio1_validacion_y_umbral.ipynb`](./starter/ejercicio1_validacion_y_umbral.ipynb).

1. Mide el mismo modelo de tarifas al azar, en el tiempo (`TODO 1`) y por zona (`TODO 2`). Compara el MAE y el RMSE.
2. Reparte los fraudes entre los pliegues (`TODO 3`) y compara tres modelos con cuatro métricas.
3. Calcula el costo de cada umbral y elige uno (`TODO 4`).
4. Calcula el KS y dibuja la calibración de dos modelos (`TODO 5`).

## Ejercicio 2: esquema de validación según el uso

**Notebook:** [`ejercicio2_esquemas.ipynb`](./starter/ejercicio2_esquemas.ipynb), con el consumo eléctrico de 30 edificios.

1. Mide el error con pliegues al azar.
2. Mide el error para el uso A: la próxima semana de edificios conocidos.
3. Mide el error para el uso B: un edificio nuevo.
4. Decide qué cifra se reporta en cada caso.
5. Compara cómo quedan repartidos los días de consumo pico.

## Ejercicio 3: umbral y calibración

**Notebook:** [`ejercicio3_umbral.ipynb`](./starter/ejercicio3_umbral.ipynb), con reingresos hospitalarios.

1. Calcula la probabilidad de cada paciente con un modelo que no lo vio.
2. Calcula la matriz de confusión, el recall y la precisión.
3. Elige el umbral según el costo de las llamadas y de los reingresos.
4. Calcula el KS.
5. Compara la calibración de un modelo normal y uno balanceado.

La última celda de los ejercicios 2 y 3 dice `OK` o `revisa` por cada paso.

## Preguntas

**1.** Un modelo estima la nota de estudiantes de 50 colegios. Se va a usar en colegios donde nunca se aplicó. ¿Cómo validas?

- A) Con pliegues por colegio, sin repetir ninguno en los dos lados.
- B) Con pliegues al azar, porque así entran alumnos de todos los colegios.
- C) Con pliegues temporales, porque las notas cambian cada año.
- D) Con pliegues estratificados, para igualar la nota de cada uno.

<details><summary>Respuesta</summary>

**A.** Al azar, el modelo valida con compañeros de los alumnos que ya vio. El error sale más bajo que el que va a tener en un colegio nuevo.

</details>

**2.** En una fábrica falla el 1% de las piezas. Un modelo tiene 99% de accuracy y 0% de recall. ¿Qué hace?

- A) Detecta casi todas las fallas y se equivoca en el 1%.
- B) Detecta la mitad de las fallas con pocas falsas alarmas.
- C) Dice siempre que la pieza está bien.
- D) Marca como falla todas las piezas que recibe.

<details><summary>Respuesta</summary>

**C.** Con recall de 0 no detecta ninguna. El 99% es la proporción de piezas buenas.

</details>

**3.** El MAE de un modelo es 4 minutos y el RMSE es 19. ¿Qué te dice?

- A) Que el modelo se equivoca 19 minutos en la mayoría de casos.
- B) Que hay un error de cálculo, porque deberían parecerse.
- C) Que el modelo está bien calibrado en los casos difíciles.
- D) Que acierta en la mayoría y falla por mucho en unos pocos.

<details><summary>Respuesta</summary>

**D.** El RMSE eleva al cuadrado cada error. Hay que mirar cuáles son esos pocos casos: a veces son un grupo que el modelo no conoce.

</details>

**4.** Una falsa alarma cuesta 5 dólares y un caso perdido 95. Las probabilidades están calibradas. ¿Desde qué probabilidad conviene actuar?

- A) Cerca de 50%, porque es el punto donde los dos errores son iguales.
- B) Cerca de 5%, porque a partir de ahí actuar cuesta menos que no hacerlo.
- C) Cerca de 95%, porque así casi nunca se paga una falsa alarma.
- D) No se puede saber sin conocer la accuracy del modelo.

<details><summary>Respuesta</summary>

**B.** Con probabilidad p, no actuar cuesta 95p y actuar cuesta 5(1 − p). Se igualan en p = 5/100. Funciona solo si la probabilidad significa lo que dice.

</details>

**5.** Un banco usa la probabilidad de impago para fijar la tasa de cada crédito. ROC AUC de 0.84. Los clientes con 30% estimado no pagan en el 9% de los casos. ¿Qué pasa?

- A) El modelo ordena mal a los clientes y hay que cambiarlo.
- B) El umbral está muy alto y conviene bajarlo a 9%.
- C) Ordena bien y está mal calibrado: cobra tasas muy altas.
- D) Nada, porque un ROC AUC de 0.84 garantiza la calibración.

<details><summary>Respuesta</summary>

**C.** El AUC solo mira el orden. Aquí la probabilidad entra en un precio, y triplicarla tiene un costo. Se corrige recalibrando.

</details>

**6.** Se prueban 8 umbrales en el conjunto de prueba y se reporta el costo del mejor. ¿Qué problema tiene esa cifra?

- A) Que sale optimista: la prueba se usó para elegir.
- B) Ninguno, porque el umbral no forma parte del modelo.
- C) Que faltan umbrales por probar entre los ocho.
- D) Que el costo no es una métrica válida para reportar.

<details><summary>Respuesta</summary>

**A.** El umbral se elige con probabilidades de validación. La prueba mide una sola vez lo que ya se decidió.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
