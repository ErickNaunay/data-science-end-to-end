# 09.2 Pipeline reproducible de features

> Objetivo: construir un pipeline que prepare los datos igual al entrenar y al responder, sin que la prueba ni el futuro se filtren en el entrenamiento.

**Lectura previa:** ["Leakage and the Reproducibility Crisis in ML-based Science"](https://arxiv.org/abs/2207.07048), Kapoor y Narayanan, arXiv, 2022 (publicado en Patterns en 2023). Lee las secciones 1, 2.4 y 4 de la versión de arXiv.

**Referencia:** [Common pitfalls and recommended practices (scikit-learn)](https://scikit-learn.org/stable/common_pitfalls.html).

## Contexto

### Fuga de información

Hay una fuga cuando el modelo aprende con información que no va a tener al momento de responder. En el notebook el resultado es muy bueno y en producción falla.

| Fuga | Cómo ocurre | Cómo se evita |
|---|---|---|
| Del target | Una columna que se llena después del hecho | Preguntar cuándo se conoce cada columna |
| Temporal | Se entrena con fechas posteriores a las de la prueba | Dividir por fecha |
| De la preparación | La mediana o la escala se calculan con todos los datos, también los de prueba | Dividir primero y usar un `Pipeline` |
| De filas repetidas | El mismo caso queda en entrenamiento y en prueba | Quitar repetidos, o dividir por grupo |
| Del promedio del target | El promedio de la categoría incluye la propia fila | `TargetEncoder` dentro del `Pipeline` |

Si un resultado es demasiado bueno, busca la fuga antes de celebrar.

### Pipeline

Un `Pipeline` junta la preparación de los datos y el modelo en un solo objeto. Con `fit` aprende la mediana, la escala y las categorías de los datos de entrenamiento. Con `predict` usa lo que aprendió, sin volver a aprender.

- `ColumnTransformer` prepara cada grupo de columnas a su manera.
- `SimpleImputer(add_indicator=True)` llena los vacíos y agrega una columna que dice cuáles eran.
- `OneHotEncoder(handle_unknown="ignore")` no da error si llega una categoría que no conoce.

`StandardScaler` usa la media y la desviación, y las dos se mueven con los atípicos. Si tienes valores muy altos que son correctos, usa `RobustScaler`, que trabaja con la mediana y el IQR.

### Una sola función

Si calculas las features en el notebook y otra persona las programa otra vez en el servicio, un día van a dar valores distintos. Por eso se escribe una sola función, en un archivo `.py`. Es el primer paso del `Pipeline` y se guarda junto con él.

Si muchos modelos usan las mismas features, las empresas las guardan en un **feature store**. Ahí está el historial, para entrenar, y el valor de hoy, para predecir. Los dos se calculan con el mismo código.

### Entrenamiento, validación y prueba

| Conjunto | Para qué | Cuántas veces |
|---|---|---|
| Entrenamiento | Aprender: el modelo, la media, las categorías | Las que haga falta |
| Validación | Elegir columnas, configuración y umbral | Muchas |
| Prueba | Medir lo que ya se decidió | Una |

`fit_transform` aprende de los datos y los transforma. Úsalo solo con entrenamiento. En validación, en la prueba y en el servicio se usa `transform`, que transforma con lo que ya aprendió.

## Ejercicio 1: pipeline de la tarifa

**Archivos:** [`ejercicio1_tarifa.py`](./starter/ejercicio1_tarifa.py) y [`features_tarifa.py`](./starter/features_tarifa.py).

1. Divide antes de calcular cualquier estadística (`TODO 1`).
2. Agrega el indicador de faltante (`TODO 2`) y acepta zonas nuevas (`TODO 3`).
3. Pon la función de features como primer paso del pipeline (`TODO 4`).
4. Guarda el pipeline, cárgalo y úsalo con dos viajes crudos. Uno sale de una zona que el modelo nunca vio y no tiene distancia.

El script también muestra qué medianas aprendió el imputador. Compáralas con las del entrenamiento y con las de todo el dataset.

## Ejercicio 2: encontrar y corregir fugas

**Archivo:** [`ejercicio2_fugas.py`](./starter/ejercicio2_fugas.py). Un compañero reporta un AUC de 1.00 en fraude.

1. Encuentra la columna que no existe al momento del cobro.
2. Quita los pagos repetidos.
3. Divide antes de aprender.
4. Arma el pipeline y entrénalo solo con el entrenamiento.
5. Calcula el AUC sin fugas.

## Ejercicio 3: pipeline completo

**Archivos:** [`ejercicio3_pipeline.py`](./starter/ejercicio3_pipeline.py) y [`features_pagos.py`](./starter/features_pagos.py).

1. Completa la función de features.
2. Arma la preparación con sus tres partes.
3. Arma el pipeline que recibe columnas crudas.
4. Guárdalo, cárgalo y responde a un pago nuevo con un método que el modelo no conoce.
5. Comprueba cómo quedó codificado ese método.

Los ejercicios 2 y 3 terminan con `OK` o `revisa` por cada paso.

## Preguntas

**1.** Un equipo tiene datos de 500 pacientes, con 300 columnas. Con todos los pacientes elige las 10 columnas más relacionadas con el diagnóstico. Después separa los datos en entrenamiento y prueba. El AUC en la prueba es de 0.91. ¿Puedes confiar en ese resultado?

- A) Sí, si repite la división varias veces y siempre sale cerca de 0.91.
- B) Sí, porque el modelo se entrenó solo con los pacientes de entrenamiento.
- C) No, porque para elegir las columnas usó también los diagnósticos de la prueba.
- D) No, porque 500 pacientes son muy pocos para cualquier modelo.

<details><summary>Respuesta</summary>

**C.** De 300 columnas, algunas se parecen al diagnóstico por casualidad. Al elegirlas con todos los pacientes, esa casualidad incluye a los de la prueba y el resultado sale mejor de lo que es. Repetir la división no lo arregla, porque las columnas ya están elegidas. Primero se separan los datos y después se eligen las columnas.

</details>

**2.** En un modelo de crédito, el 20% de las solicitudes no dice cuánto gana la persona. Quienes dejan ese dato vacío dejan de pagar el doble que los demás. Llenas los vacíos con la mediana. ¿Qué más haces?

- A) Agrego una columna que dice si el ingreso estaba vacío.
- B) Quito esas solicitudes, para entrenar solo con ingresos reales.
- C) Cambio la mediana por 0, porque esas personas no tienen ingresos.
- D) Nada más, porque la mediana es un valor razonable.

<details><summary>Respuesta</summary>

**A.** Con la mediana sola, esas personas parecen tener un ingreso normal, y se pierde la señal de que pagan peor. Quitarlas tampoco sirve: van a seguir llegando solicitudes así. Un 0 dice que no ganan nada, y eso no lo sabes.

</details>

**3.** Un cliente recibe un puntaje de 0.72 en el notebook. El servicio usa el mismo archivo del modelo, recibe los mismos datos del cliente y responde 0.41. ¿Qué revisas primero?

- A) Si los clientes cambiaron desde que se entrenó el modelo.
- B) Si el modelo tuvo suficientes datos de clientes parecidos en el entrenamiento.
- C) Si el servicio usa el mismo umbral que el notebook para aprobar una solicitud.
- D) Si las columnas se calculan con el mismo código en el notebook y en el servicio.

<details><summary>Respuesta</summary>

**D.** Con el mismo modelo y el mismo cliente, el puntaje solo puede cambiar si cambian las columnas que recibe el modelo. El umbral se aplica después del puntaje. Los datos de entrenamiento o los clientes nuevos no explican dos respuestas para un mismo caso.

</details>

**4.** Un modelo se entrenó con pedidos de 100 ciudades. `OneHotEncoder(handle_unknown="ignore")` creó una columna de 0 y 1 para cada una. Hoy llega un pedido de una ciudad que no estaba en los datos. ¿Qué recibe el modelo en esas columnas?

- A) 101 columnas, con un 1 en la nueva.
- B) Las mismas 100 columnas, todas en 0.
- C) Las mismas 100 columnas, con un 1 en la ciudad más frecuente.
- D) Nada, porque el servicio responde con un error.

<details><summary>Respuesta</summary>

**B.** El modelo siempre recibe las columnas con las que aprendió. Con `ignore`, una ciudad desconocida queda en ceros y el servicio responde. Esa respuesta no usa nada sobre la ciudad, así que conviene contar cuántas llegan y entrenar otra vez cuando sean muchas.

</details>

**5.** Un equipo prueba 40 configuraciones de un modelo. Mide las 40 con el conjunto de prueba, se queda con la mejor y le reporta ese error a la gerencia. ¿Cuál es el problema?

- A) El error real va a ser mayor, porque usó la prueba para elegir.
- B) Ninguno, porque el modelo nunca se entrenó con los datos de la prueba.
- C) Probó demasiadas. Con 5 configuraciones sí se puede elegir con la prueba.
- D) El error real va a ser menor, porque midió con pocos datos.

<details><summary>Respuesta</summary>

**A.** De 40 intentos, alguno sale bien en esos datos por suerte. Para elegir se usa validación, y la prueba se usa una sola vez, al final. Con 5 configuraciones el problema es más pequeño, pero es el mismo.

</details>

**6.** El servicio de predicción recibe una solicitud a la vez. Un compañero escala cada solicitud con `fit_transform`, porque "así siempre está actualizado". ¿Qué recibe el modelo?

- A) Los mismos valores que en el entrenamiento, porque el escalador recuerda lo que aprendió.
- B) Un error, porque un escalador que ya aprendió no puede volver a aprender.
- C) Valores más exactos, porque la media y la desviación son de los datos más recientes.
- D) Ceros en todas las columnas numéricas, porque la media de una sola fila es la misma fila.

<details><summary>Respuesta</summary>

**D.** `fit_transform` olvida lo anterior y calcula la media de lo que recibe. Con una fila, el valor menos su media es 0. El servicio debe usar `transform`, con la media y la desviación del entrenamiento.

</details>

## Entrega

Los ejercicios 2 y 3, con `features_pagos.py` y la salida de cada script en el mensaje del pull request. Los archivos `.joblib` no se suben.
