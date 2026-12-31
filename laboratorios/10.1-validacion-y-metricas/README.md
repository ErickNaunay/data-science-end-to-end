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

Con una clase muy poco frecuente, dos modelos pueden tener el mismo ROC AUC y muy distinta precisión. La curva ROC divide las falsas alarmas para todos los casos negativos, que son muchísimos. La curva de precisión y recall las compara con los aciertos, y por eso muestra la diferencia.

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

**1.** Un ministerio tiene notas de estudiantes de 50 colegios y quiere un modelo que estime la nota en colegios donde nunca se tomó la prueba. ¿Cómo separas los datos para medir el error que va a tener?

- A) Al azar: así el modelo aprende de los 50 colegios y también valida con los 50.
- B) Por colegio: todos los estudiantes de un mismo colegio quedan en entrenamiento o en validación.
- C) Al azar y por nota: así hay la misma proporción de notas altas y bajas en los dos lados.
- D) Por fecha: los estudiantes más recientes quedan en validación, porque las notas cambian cada año.

<details><summary>Respuesta</summary>

**B.** En la vida real, el modelo no va a conocer a ningún estudiante del colegio nuevo. Con una división al azar valida con compañeros de quienes ya vio, y el error sale más bajo que el que va a tener.

</details>

**2.** En una fábrica, 1 de cada 100 piezas tiene una falla. El proveedor de un modelo dice que acierta el 99% de las veces. Al revisarlo, su recall es de 0%. ¿Qué hace ese modelo?

- A) Marca todas las piezas como defectuosas, y por eso no deja pasar ninguna falla.
- B) Detecta la mitad de las fallas, y el resto de los aciertos son piezas buenas.
- C) Detecta la falla en 99 de cada 100 piezas defectuosas y se equivoca en una.
- D) Responde siempre que la pieza está bien, y acierta en las 99 que no tienen falla.

<details><summary>Respuesta</summary>

**D.** El recall dice qué parte de las fallas encuentra, y aquí no encuentra ninguna. El 99% es la proporción de piezas buenas. Cuando un caso es raro, la accuracy dice muy poco.

</details>

**3.** Un modelo estima cuánto tarda una entrega. El MAE es de 4 minutos y el RMSE es de 19. Prometes al cliente un tiempo con 10 minutos de margen. ¿Qué haces antes de confiar en ese margen?

- A) Nada: el MAE de 4 minutos dice que casi todos los pedidos entran en los 10 minutos.
- B) Aumentar el margen a 19 minutos, porque ese es el error de la mayoría de los pedidos.
- C) Buscar los pocos pedidos en que falla por mucho, porque el RMSE muestra que existen.
- D) Revisar el cálculo, porque el MAE y el RMSE usan los mismos errores y deben parecerse.

<details><summary>Respuesta</summary>

**C.** El RMSE eleva cada error al cuadrado, así que unos pocos errores enormes lo suben mucho. El MAE no los muestra. Puede ser una zona, una hora o un tipo de pedido que el modelo no conoce.

</details>

**4.** Un banco usa un modelo que estima la probabilidad de que un pago sea fraude. Revisar un pago cuesta 5 dólares. Un fraude que no se revisa cuesta 95. Las probabilidades están bien calibradas. ¿Desde qué probabilidad conviene revisar?

- A) Desde cerca de 5%, porque ahí la pérdida esperada empieza a superar el costo de revisar.
- B) Desde 50%, porque a partir de ahí es más probable que el pago sea fraude.
- C) Desde cerca de 95%, porque así casi nunca se gasta en revisar un pago bueno.
- D) Desde la probabilidad promedio de los pagos, porque separa los más riesgosos del resto.

<details><summary>Respuesta</summary>

**A.** Si la probabilidad es de 10%, no revisar pierde en promedio 9.50 dólares y revisar cuesta 5. El punto en que se igualan es 5 / 95 = 5.3%. Funciona solo si un 10% estimado significa que 1 de cada 10 es fraude.

</details>

**5.** Un banco fija la tasa de interés de cada crédito con la probabilidad de impago que estima un modelo. El ROC AUC es de 0.84. De los clientes con 30% estimado, no paga el 9%. ¿Qué problema tiene el banco?

- A) El modelo ordena mal a los clientes, porque los de 30% pagan casi siempre.
- B) Ninguno: con un AUC de 0.84, las probabilidades se pueden usar como están.
- C) El umbral es demasiado alto, y al bajarlo a 9% las tasas quedan corregidas.
- D) El modelo ordena bien a los clientes, pero estima un riesgo mayor que el real.

<details><summary>Respuesta</summary>

**D.** El AUC mide si los clientes que no pagan reciben un puntaje mayor que los que sí pagan. No mide si 30% significa 30%. Aquí la probabilidad entra en un precio, así que hay que recalibrarla. No hay un umbral que mover: cada cliente recibe una tasa.

</details>

**6.** Dos modelos detectan una enfermedad que tiene 1 de cada 1000 personas. Los dos tienen un ROC AUC de 0.95. En la curva de precisión y recall, con un recall de 80%, el primero tiene 30% de precisión y el segundo, 4%. ¿Qué significa para el hospital?

- A) Que son iguales para el hospital, porque el ROC AUC resume todos los umbrales en un número.
- B) Que el segundo encuentra a menos enfermos, porque su precisión es más baja.
- C) Que con el primero, 3 de cada 10 avisos son enfermos reales, y con el segundo, 4 de cada 100.
- D) Que el primero es peor para pacientes sanos, porque da más avisos que el segundo.

<details><summary>Respuesta</summary>

**C.** Los dos encuentran a 80 de cada 100 enfermos. La diferencia es cuántas personas sanas reciben un aviso. La curva ROC lo esconde, porque divide las falsas alarmas para un número enorme de sanos. Con casos raros conviene mirar también la de precisión y recall.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
