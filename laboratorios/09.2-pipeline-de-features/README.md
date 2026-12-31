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

### Entrenamiento, validación y prueba

| Conjunto | Para qué | Cuántas veces |
|---|---|---|
| Entrenamiento | Aprender: el modelo, la media, las categorías | Las que haga falta |
| Validación | Elegir columnas, configuración y umbral | Muchas |
| Prueba | Medir lo que ya se decidió | Una |

Todo lo que se aprende de los datos se aprende con entrenamiento. `fit_transform` aprende y transforma. `transform` usa lo que ya aprendió, y es lo que corresponde en validación, en la prueba y en el servicio.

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

**1.** Un equipo tiene 300 columnas y 500 pacientes. Escala todas las columnas, elige las 10 con mayor correlación con el diagnóstico y después separa entrenamiento y prueba. El modelo tiene un AUC de 0.91 en la prueba. ¿Qué dices de ese resultado?

- A) Que es válido si se repite la división varias veces y el promedio se mantiene cerca de 0.91.
- B) Que está inflado: 500 pacientes son pocos. Hay que conseguir más datos antes de escalar.
- C) Que es válido: el modelo se entrenó solo con los pacientes de entrenamiento.
- D) Que está inflado: la selección usó los diagnósticos de la prueba. Hay que separar primero.

<details><summary>Respuesta</summary>

**D.** Entre 300 columnas, algunas se parecen al diagnóstico por casualidad. Al elegirlas con todos los pacientes, esa casualidad incluye a los de la prueba. Repetir la división no lo corrige, porque las columnas ya se eligieron con todos. El escalado también vio la prueba, aunque suele inflar menos.

</details>

**2.** En un modelo de crédito, el 20% de las solicitudes no tiene el ingreso. Quienes no lo escriben dejan de pagar el doble que los demás. Imputas el ingreso con la mediana. ¿Qué más conviene hacer?

- A) Usar 0 en lugar de la mediana, para que el modelo sepa que esas personas no tienen ingreso.
- B) Agregar una columna que indique si el ingreso faltaba, porque ese vacío ayuda a predecir.
- C) Nada más: la mediana es un valor razonable y no cambia el centro de la columna.
- D) Quitar esas solicitudes del entrenamiento, para que el modelo aprenda solo de ingresos reales.

<details><summary>Respuesta</summary>

**B.** Con la mediana sola, esas personas parecen tener un ingreso normal y se pierde la señal. Quitarlas deja al modelo sin saber qué hacer cuando llegue otra solicitud sin ingreso. Un 0 dice algo que no es cierto.

</details>

**3.** Un cliente recibe un puntaje de 0.72 en el notebook. El servicio usa el mismo archivo del modelo, recibe los mismos datos del cliente y responde 0.41. ¿Qué revisas primero?

- A) Si los clientes cambiaron desde que se entrenó el modelo.
- B) Si el modelo tuvo suficientes datos de clientes parecidos en el entrenamiento.
- C) Si el servicio usa el mismo umbral que el notebook para aprobar una solicitud.
- D) Si las columnas se calculan con el mismo código en el notebook y en el servicio.

<details><summary>Respuesta</summary>

**D.** Con el mismo modelo y el mismo cliente, el puntaje solo puede cambiar si cambian las columnas que recibe el modelo. El umbral se aplica después del puntaje. Los datos de entrenamiento o los clientes nuevos no explican dos respuestas para un mismo caso.

</details>

**4.** Un modelo se entrenó con pedidos de 100 ciudades. Llega un pedido de una ciudad nueva y el servicio responde con un error. ¿Qué cambio corrige la causa y te permite seguir atendiendo?

- A) Reemplazar toda ciudad nueva por la que más pedidos tiene, y registrar el cambio.
- B) Configurar el codificador para que ignore ciudades desconocidas y contar cuántas llegan.
- C) Rechazar los pedidos de ciudades nuevas hasta tener datos para entrenar otra vez.
- D) Codificar las ciudades del 1 al 100 y asignar el 101 a la ciudad que llegó.

<details><summary>Respuesta</summary>

**B.** Con todas las columnas de ciudad en 0, el modelo usa el resto de la información. Si llegan muchas ciudades nuevas, hay que reentrenar. Asignar la ciudad más común inventa un dato. El modelo nunca vio el 101.

</details>

**5.** Un equipo prueba 40 configuraciones de un modelo. Mide todas con el conjunto de prueba, elige la mejor y reporta ese error a la gerencia. ¿Qué está mal y cómo se corrige?

- A) No está mal, porque el modelo nunca se entrenó con los datos de la prueba. Se puede reportar.
- B) Está mal que sean 40, porque el azar aumenta. Con 5 configuraciones se puede elegir con la prueba.
- C) El error sale optimista, porque la prueba sirvió para elegir. Se elige con validación y se mide una vez con la prueba.
- D) El error sale pesimista, porque probó con pocos datos. Se junta la prueba con el entrenamiento y se mide otra vez.

<details><summary>Respuesta</summary>

**C.** De 40 intentos, alguno sale bien en esos datos por suerte. La prueba tiene que ser como un cliente nuevo: datos que no influyeron en ninguna decisión. Con 5 intentos el problema es menor, pero sigue ahí.

</details>

**6.** El servicio de predicción recibe una solicitud a la vez. Un compañero llama a `fit_transform` del escalador con cada solicitud, porque "así siempre está actualizado". ¿Qué recibe el modelo?

- A) Ceros en todas las columnas numéricas, porque la media de una sola fila es la misma fila.
- B) Valores más exactos, porque la media y la desviación son de los datos más recientes.
- C) Un error, porque un escalador que ya aprendió no puede volver a aprender.
- D) Los mismos valores que en el entrenamiento, porque el escalador recuerda lo que aprendió.

<details><summary>Respuesta</summary>

**A.** `fit_transform` olvida lo anterior y calcula la media de lo que recibe. Con una fila, el valor menos su media es 0. El servicio debe usar `transform`, con la media y la desviación del entrenamiento.

</details>

## Entrega

Los ejercicios 2 y 3, con `features_pagos.py` y la salida de cada script en el mensaje del pull request. Los archivos `.joblib` no se suben.
