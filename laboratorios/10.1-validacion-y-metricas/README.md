# 10.1 Esquemas de validación y métricas de evaluación

> Objetivo: elegir el esquema de validación que imita el uso del modelo y la métrica que corresponde al costo de cada error.

**Lectura previa:** ["How (and why) to create a good validation set"](https://www.fast.ai/posts/2017-11-13-validation-sets.html), Rachel Thomas, fast.ai.

**Referencias:**

- [Tuning the decision threshold (scikit-learn)](https://scikit-learn.org/stable/modules/classification_threshold.html)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 6: Model Development and Offline Evaluation

## Contexto

Antes de entrenar varios modelos, decide cómo los vas a medir. La medición tiene que parecerse a cómo se va a usar el modelo. Si no se parece, puedes elegir el modelo equivocado sin darte cuenta.

### Esquema de validación

| Situación | Esquema | En scikit-learn |
|---|---|---|
| Los casos nuevos se parecen a los que ya tienes | Al azar | `KFold(shuffle=True)` |
| Hay que predecir el futuro | Temporal | `TimeSeriesSplit` |
| El modelo va a trabajar con clientes, zonas o equipos que nunca vio | Por grupo | `GroupKFold` |
| Los casos se parecen y la clase que importa es poco frecuente | Estratificado | `StratifiedKFold` |

En la validación cruzada divides los datos en partes, llamadas pliegues. Entrenas con todas menos una y mides con la que dejaste fuera, y repites hasta usar todas. El conjunto de prueba no entra en esto: se usa una sola vez, al final.

### Métricas de regresión

| Métrica | Cómo se calcula | Qué dice |
|---|---|---|
| MAE | Σ \|real − estimado\| / n | El error promedio, en la unidad de lo que predices |
| RMSE | raíz( Σ (real − estimado)² / n ) | Parecido, pero los errores grandes pesan más |
| R² | 1 − Σ (real − estimado)² / Σ (real − promedio)² | 1 es perfecto. 0 es igual que responder siempre el promedio |
| MAPE | promedio de \|real − estimado\| / real | El error en porcentaje. No sirve si el valor real puede ser 0 |

Mira el MAE y el RMSE juntos: si el RMSE es mucho mayor, hay unos pocos casos en que el modelo se equivoca por mucho.

### Métricas de clasificación

Cada caso cae en una de cuatro casillas:

| | El modelo lo marcó | El modelo no lo marcó |
|---|---|---|
| Era fraude | Verdadero positivo (VP) | Falso negativo (FN): se escapó |
| No era fraude | Falso positivo (FP): falsa alarma | Verdadero negativo (VN) |

Con esas cuatro cuentas se calcula casi todo:

```
exactitud (accuracy) = (VP + VN) / total
precisión            = VP / (VP + FP)
recall               = VP / (VP + FN)
F1                   = 2 × precisión × recall / (precisión + recall)
falsas alarmas (FPR) = FP / (FP + VN)
```

La exactitud dice cuántas veces acierta el modelo. Si solo el 5% de los pagos son fraude, un modelo que siempre dice "no es fraude" acierta el 95% y no sirve para nada. Por eso se usan otras métricas:

| Métrica | Pregunta |
|---|---|
| Recall | De los fraudes, ¿cuántos detecté? |
| Precisión | De las alarmas, ¿cuántas eran fraude? |
| PR AUC | Si quiero encontrar más fraudes, ¿cuánta precisión pierdo? |
| ROC AUC | ¿Qué tan seguido un fraude recibe más puntaje que un pago legítimo? |
| KS | ¿Cuál es la mayor separación entre los dos grupos? |

Cuando lo que buscas es muy raro, dos modelos pueden tener el mismo ROC AUC y uno puede dar muchas más falsas alarmas que el otro. En esos casos mira también la precisión.

### Umbral

Es la probabilidad desde la que actúas. Se elige con lo que cuesta cada error, usando los datos de validación. Un buen modelo con un mal umbral puede salir muy caro.

```
costo = FN × costo de un caso que se escapa + FP × costo de una falsa alarma
```

Calcula el costo de cada umbral y quédate con el menor. Si las probabilidades del modelo son reales, puedes estimarlo sin la tabla:

```
umbral = costo de la falsa alarma / (costo de la falsa alarma + costo del caso que se escapa)
```

### Calibración

Un modelo está calibrado si sus probabilidades se cumplen: de los pagos a los que les dio 20%, cerca de 20 de cada 100 son fraude. Importa cuando usas la probabilidad en una cuenta, por ejemplo para poner un precio. Si entrenas dándole más peso a los fraudes, encuentras más, pero las probabilidades dejan de cumplirse. El Brier mide qué tan lejos están las probabilidades de lo que pasó, y más bajo es mejor.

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

**1.** Tienes notas de estudiantes de 50 colegios. Quieres un modelo que estime las notas en colegios nuevos, que no están en tus datos. ¿Cómo separas los datos para saber cuánto se va a equivocar en un colegio nuevo?

- A) Por colegio: unos colegios completos para entrenar y otros para validar.
- B) Al azar, cuidando que haya notas altas y bajas en los dos lados.
- C) Por fecha: los estudiantes más recientes quedan para validar.
- D) Al azar: así el modelo aprende de los 50 colegios y también valida con los 50.

<details><summary>Respuesta</summary>

**A.** En un colegio nuevo, el modelo no conoce a ningún estudiante. Si separas al azar, valida con compañeros de los que ya vio, y el error sale más bajo del que va a tener.

</details>

**2.** De 10 000 pagos, 200 son fraude. El modelo A dice que todos los pagos están bien. El modelo B detecta 150 fraudes y marca por error 500 pagos buenos. Dejar pasar un fraude cuesta 100 dólares, y revisar un pago bueno cuesta 4. ¿Cuál usas?

- A) El A, porque acierta en el 98% de los pagos y el B en el 94.5%.
- B) El A, porque no molesta a ningún cliente bueno.
- C) El B, porque cuesta 7000 dólares y el A cuesta 20 000.
- D) Cualquiera, porque los dos aciertan en más del 90%.

<details><summary>Respuesta</summary>

**C.** El A se equivoca 200 veces y su exactitud es 9800 / 10 000 = 98%. El B se equivoca 50 + 500 = 550 veces, y la suya es 94.5%. Pero los errores no cuestan lo mismo: el A pierde 200 × 100 = 20 000 dólares y el B, 50 × 100 + 500 × 4 = 7000. Cuando lo que buscas es poco frecuente, la exactitud engaña.

</details>

**3.** Un modelo estima cuánto tarda una entrega. En promedio se equivoca 4 minutos (MAE). El RMSE, que crece mucho cuando hay errores grandes, es de 19. Quieres prometerle al cliente un tiempo con 10 minutos de margen. ¿Es seguro?

- A) Sí, porque se equivoca 4 minutos y el margen es de 10.
- B) No, porque en la mayoría de los pedidos se equivoca 19 minutos.
- C) No se sabe, porque los dos números deberían ser iguales y uno está mal.
- D) Todavía no, porque en algunos pedidos se equivoca por mucho.

<details><summary>Respuesta</summary>

**D.** Si todos los errores fueran parecidos, el RMSE estaría cerca de 4. Que sea 19 dice que hay unos pocos errores enormes. Antes de prometer hay que ver cuáles son. Puede ser una zona, una hora o un tipo de pedido que el modelo no conoce.

</details>

**4.** Un modelo estima la probabilidad de que un pago sea fraude, y esa probabilidad es confiable: de los pagos con 10%, 10 de cada 100 son fraude. Revisar un pago cuesta 5 dólares. Dejar pasar un fraude cuesta 95. ¿Desde qué probabilidad conviene revisar?

- A) Desde el promedio de todos los pagos.
- B) Desde 5%, más o menos.
- C) Desde 50%, porque ahí es más probable que sea fraude.
- D) Desde 95%, para no gastar en revisar pagos buenos.

<details><summary>Respuesta</summary>

**B.** Con 10% de probabilidad, no revisar cuesta en promedio 0.10 × 95 = 9.50 dólares, y revisar cuesta 5. Conviene revisar. Los dos costos se igualan en 5 / 95 = 5.3%.

</details>

**5.** Un banco decide la tasa de interés de cada crédito con la probabilidad de no pago que estima un modelo. El modelo ordena bien a los clientes: los que no pagan casi siempre reciben una probabilidad más alta. Pero de cada 100 clientes a los que les dio 30%, solo 9 no pagaron. ¿Qué problema tiene el banco?

- A) Les cobra de menos, porque el modelo dice un riesgo menor que el real.
- B) Ninguno, porque lo que importa es que el modelo ordene bien.
- C) Les cobra de más, porque el modelo dice un riesgo mayor que el real.
- D) Les cobra a los clientes equivocados, porque el modelo los ordena mal.

<details><summary>Respuesta</summary>

**C.** Ordenar bien no es lo mismo que dar la probabilidad correcta. Aquí el 30% debería ser 9%, y esa cifra entra en el precio del crédito. Se dice que el modelo no está calibrado, y se corrige sin cambiar el orden de los clientes.

</details>

**6.** Un modelo revisa 1000 radiografías. 100 tienen una fractura. El modelo marca 120, y en 80 de ellas sí hay una fractura. ¿Cuáles son su precisión y su recall?

- A) Precisión de 80% y recall de 66.7%.
- B) Precisión de 66.7% y recall de 80%.
- C) Precisión de 94% y recall de 80%.
- D) Precisión de 66.7% y recall de 94%.

<details><summary>Respuesta</summary>

**B.** La precisión mira lo que el modelo marcó: 80 de 120 son fracturas, 66.7%. El recall mira las fracturas que existen: encontró 80 de 100. El 94% es la exactitud: se equivocó en 40 radiografías que marcó de más y en 20 fracturas que no vio, así que acertó 940 de 1000.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
