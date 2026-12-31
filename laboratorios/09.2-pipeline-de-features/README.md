# 09.2 Pipeline reproducible de features

> Objetivo: construir un pipeline que prepare los datos igual al entrenar y al responder, sin que la prueba ni el futuro se filtren en el entrenamiento.

**Lectura previa:** ["Leakage and the Reproducibility Crisis in ML-based Science"](https://arxiv.org/abs/2207.07048), Kapoor y Narayanan, arXiv, 2022 (publicado en Patterns en 2023). Lee las secciones 1, 2.4 y 4 de la versión de arXiv.

**Referencia:** [Common pitfalls and recommended practices (scikit-learn)](https://scikit-learn.org/stable/common_pitfalls.html).

## Contexto

### Fuga de información

El modelo recibe algo que no va a tener cuando responda. El resultado en el notebook es muy bueno y en producción se cae.

| Fuga | Cómo ocurre | Cómo se evita |
|---|---|---|
| Del target | Una columna que se llena después del hecho | Preguntar cuándo se conoce cada columna |
| Temporal | Se entrena con fechas posteriores a las de la prueba | Dividir por fecha |
| De la preparación | La mediana o la escala se calculan con todo el dataset | Dividir primero y usar un `Pipeline` |
| De filas repetidas | El mismo caso queda en entrenamiento y en prueba | Quitar repetidos, o dividir por grupo |
| Del promedio del target | El promedio de la categoría incluye la propia fila | `TargetEncoder` dentro del `Pipeline` |

Un resultado demasiado bueno es una señal. Antes de celebrarlo, busca la fuga.

### Pipeline

Un `Pipeline` encadena pasos y se comporta como un solo modelo. `fit` aprende la mediana, la escala y las categorías con el entrenamiento. `predict` aplica lo aprendido, sin aprender otra vez.

- `ColumnTransformer` prepara cada grupo de columnas a su manera.
- `SimpleImputer(add_indicator=True)` rellena y deja una columna que dice qué faltaba.
- `OneHotEncoder(handle_unknown="ignore")` responde aunque llegue una categoría nueva.

`StandardScaler` usa la media y la desviación, y las dos se mueven con los atípicos. Si hay valores extremos legítimos, `RobustScaler` usa la mediana y el IQR.

### Una sola función

Si las features se calculan en el notebook y otra persona las programa de nuevo en el servicio, tarde o temprano difieren. La función vive en un archivo `.py`, es el primer paso del `Pipeline` y se guarda con él.

Cuando muchos modelos usan las mismas features, las empresas las guardan en un **feature store**: el historial para entrenar y el valor actual para predecir, calculados con el mismo código.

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

**1.** Un equipo escala las columnas, selecciona las 10 mejores según su correlación con el target y después divide en entrenamiento y prueba. ¿Dónde hay fuga?

- A) Solo en la selección, porque escalar no usa el target.
- B) Solo en el escalado, porque la correlación es una medida simple.
- C) En los dos pasos, porque ambos aprendieron de la prueba.
- D) En ninguno, porque el modelo se entrena solo con el entrenamiento.

<details><summary>Respuesta</summary>

**C.** El escalador conoció la media de la prueba y la selección usó sus respuestas. La segunda suele inflar mucho más el resultado.

</details>

**2.** `ingreso` falta en el 20% de las solicitudes de crédito, y quienes no lo escriben pagan peor. Se imputa con la mediana. ¿Qué agregas?

- A) Una columna que diga si el ingreso faltaba.
- B) Un segundo modelo solo para esas solicitudes.
- C) Un filtro que quite esas solicitudes del entrenamiento.
- D) Un ingreso de 0 en lugar de la mediana.

<details><summary>Respuesta</summary>

**A.** La ausencia predice por sí misma. Con la mediana sola, esas personas parecen tener un ingreso normal.

</details>

**3.** El modelo tiene un AUC de 0.86 en validación. En el servicio, el mismo cliente recibe un puntaje distinto al del notebook. ¿Qué revisas primero?

- A) Si el servicio recibe más solicitudes que las que hubo en validación.
- B) Si las features se calculan con el mismo código en los dos lados.
- C) Si el umbral del servicio es distinto al del notebook.
- D) Si el modelo tiene suficientes datos de entrenamiento.

<details><summary>Respuesta</summary>

**B.** Es el mismo cliente y el mismo modelo, así que cambió la entrada. El umbral no mueve el puntaje.

</details>

**4.** Llega un pedido de una ciudad que no estaba en el entrenamiento y el servicio responde con un error. ¿Qué lo arregla?

- A) Reentrenar el modelo cada vez que aparezca una ciudad nueva.
- B) Reemplazar la ciudad por la que más pedidos tiene.
- C) Codificar las ciudades con números del 1 al 100.
- D) Configurar el codificador para ignorar categorías desconocidas.

<details><summary>Respuesta</summary>

**D.** Con todas sus columnas en 0, el modelo usa el resto de la información. Conviene contar cuántas llegan: si son muchas, hay que reentrenar.

</details>

**5.** Un modelo de cancelación usa `ultima_factura_pagada`. En el historial, quienes cancelaron la tienen vacía porque el sistema la borra al cerrar la cuenta. ¿Qué es?

- A) Una fuga: el vacío aparece después de la cancelación.
- B) Un faltante MAR, que se imputa usando otras columnas.
- C) Un problema de tipos, porque la columna debería ser fecha.
- D) Una señal válida, porque separa muy bien a los dos grupos.

<details><summary>Respuesta</summary>

**A.** El día en que hay que predecir, la cuenta sigue abierta y la columna está llena. El modelo aprendió a reconocer cuentas ya cerradas.

</details>

**6.** ¿Qué pasa si se llama `fit_transform` sobre el conjunto de prueba?

- A) Nada, porque el modelo ya terminó de entrenar.
- B) La prueba queda más limpia que con `transform`.
- C) La prueba se prepara con sus propias estadísticas y no con las aprendidas.
- D) El pipeline se detiene porque ya aprendió una vez.

<details><summary>Respuesta</summary>

**C.** En producción llega una fila a la vez y no hay estadísticas propias. La prueba tiene que pasar por lo mismo que pasará cada caso nuevo.

</details>

## Entrega

Los ejercicios 2 y 3, con `features_pagos.py` y la salida de cada script en el mensaje del pull request. Los archivos `.joblib` no se suben.
