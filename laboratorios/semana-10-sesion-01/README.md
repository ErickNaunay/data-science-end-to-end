# Semana 10, Sesión 1: Entrenamiento y comparación de modelos I: línea base y ensamblajes

> Objetivo de la sesión: entrenar un modelo de línea base y un modelo de ensamblaje sobre los datos preparados de tu proyecto, y aplicar regularización cuando el modelo se sobreajusta, sin derivar la matemática del descenso de gradiente.

**Lectura previa de esta sesión:** ["Ensembles in Machine Learning"](https://towardsdatascience.com/ensembles-in-machine-learning-9128215629d1/), Towards Data Science.

**Referencia de esta sesión:** [Ensemble methods (documentación oficial de scikit-learn)](https://scikit-learn.org/stable/modules/ensemble.html).

## Requisitos antes de esta sesión

Nada nuevo que instalar: todo lo de hoy está en scikit-learn, que ya usaste la sesión pasada. Ten a mano el script `pipeline_proyecto.py` de tu proyecto, de la Semana 9, Sesión 2.

Los laboratorios de hoy son notebooks: entrenar y comparar modelos es experimentar, y en un notebook vuelves a correr solo el modelo que cambiaste, sin reentrenar los demás. La preparación no se copia en el notebook: se importa del script, para que todos los modelos usen exactamente la misma.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es un ensamblaje, y en qué se diferencian bagging y boosting en la forma de combinar sus modelos?**

Un ensamblaje combina estimaciones. En bagging se ajustan modelos sobre remuestreos y se promedian; en boosting cada etapa corrige errores residuales de las anteriores. Explicación propia basada en los métodos del laboratorio.

**¿Por qué un promedio de muchos árboles puede equivocarse menos que el mejor de esos árboles por separado?**

Si los árboles cometen errores distintos, algunos se compensan al promediarlos. El beneficio baja cuando los árboles cometen errores muy correlacionados.

## Pregunta de apertura

Ya tienes los datos listos para entrenar. Si entrenas dos modelos sobre el mismo conjunto y uno da un error mucho menor en entrenamiento que en prueba, ¿qué le está pasando?

Una brecha positiva grande sugiere que el modelo está aprendiendo particularidades del entrenamiento. Verificaría la estabilidad en otras divisiones.

## Ejercicio 1: línea base, un árbol y un bosque

Notebook: [`starter/ejercicio1_linea_base_y_ensamblaje.ipynb`](./starter/ejercicio1_linea_base_y_ensamblaje.ipynb), sobre [`starter/viajes_features.csv`](./starter/viajes_features.csv), el mismo de la sesión pasada. La preparación de la Semana 9 está en [`starter/preparacion_taxis.py`](./starter/preparacion_taxis.py) y el notebook la importa. Ya trae una función `evaluar` que entrena cada modelo, mide el error absoluto medio en entrenamiento y en prueba, y lo registra en una tabla. Los 4 `TODO` son los modelos, cada uno en su celda. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1):** la línea base predice siempre la mediana de la tarifa. ¿Cuánto esperas que se equivoque en promedio? ¿Para qué sirve un modelo que no usa ninguna columna?

La mediana minimiza el error absoluto entre predictores constantes. Su error esperado es la desviación absoluta media respecto de esa mediana. Sirve como referencia para medir el valor de las variables.

**Respuesta 2 (TODO 2):** un árbol sin límite puede seguir partiendo los datos hasta dejar un viaje por hoja. ¿Qué error esperas en entrenamiento, y qué esperas en prueba?

Esperaría un error de entrenamiento cercano a cero y mayor error al generalizar a viajes nuevos.

**Respuesta 3 (TODO 3 y 4):** ¿qué esperas que pase con la brecha entre entrenamiento y prueba al limitar la profundidad? ¿Y con 200 árboles promediados?

Limitar la profundidad reduce la capacidad de memorizar. Promediar árboles reduce la varianza, aunque el tamaño de la brecha también depende del ajuste de cada árbol.

**Lo que confirmó la tabla, TODO por TODO:**

| Modelo | MAE entrenamiento | MAE prueba | Brecha |
|---|---:|---:|---:|
| Mediana | 13,1998 | 12,5308 | −0,6690 |
| Árbol libre | 0,0029 | 1,7017 | 1,6988 |
| Profundidad 8 | 1,0098 | 1,2728 | 0,2630 |
| Bosque | 0,4739 | 1,3016 | 0,8276 |

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Pendiente de la votación individual en clase. Las opciones A–D no están en el enunciado.

**Tu razonamiento:**

Pendiente del enunciado y de la opción elegida en clase.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Pendiente de discusión en pareja.

## Ejercicio 2: regularizar una regresión que se sobreajusta

Solo o en pareja. Notebook: [`starter/ejercicio2_regularizacion.ipynb`](./starter/ejercicio2_regularizacion.ipynb), sobre el mismo `viajes_features.csv` y con la misma preparación importada. Mismo esqueleto del Ejercicio 1; `evaluar` acepta además `grado_interacciones=3`, que agrega como columnas todos los productos entre columnas hasta grado 3. Los pasos 1 a 3 tienen `TODO`; los pasos 4 y 5 solo tienen la comprobación. Complétalos hasta que todas digan `OK`.

**Respuesta 1:** ¿cuántas columnas recibe la regresión con interacciones de grado 3, y cuántas filas de entrenamiento hay? ¿Qué tiene que ver esa comparación con el error en prueba que obtuviste?

Hay 3.275 columnas para 2.380 ejemplos. Muchas interacciones son redundantes o escasas. El sistema mal condicionado admite coeficientes enormes que producen extrapolaciones inestables.

**Respuesta 2:** ¿qué cambió entre `lineal grado 3` y `ridge grado 3` en el error de entrenamiento, y qué cambió en el de prueba? ¿Por qué Ridge empeora un poco en entrenamiento?

Con Ridge el MAE de entrenamiento subió de 0,8960 a 1,0272. En prueba cayó de aproximadamente 1,75 mil millones a 1,3209. La penalización limita los coeficientes y permite sacrificar un poco de ajuste para estabilizar la predicción.

**Respuesta 3:** ¿qué modelo quedó mejor en prueba? ¿Cuánto mejor que la línea base?

En el ejercicio 2 ganó gradient boosting con MAE 1,2754, una reducción de USD 11,2554 por viaje respecto de la mediana.

**Si terminas antes:** la brecha de la línea base es negativa (se equivoca menos en prueba que en entrenamiento). ¿Cómo puede pasar eso con un modelo que no aprende nada?

Las particiones tienen distribuciones empíricas distintas. En esta división, los viajes de prueba quedan en promedio más cerca de la mediana aprendida.

## Ejercicio 3: los primeros modelos de tu proyecto

Usa tu pipeline de la Semana 9, Sesión 2, con la misma división de entrenamiento y prueba. Esta vez no hay plantilla: escribe el notebook tú.

### Entregable 1: `modelos_proyecto.ipynb`

Un notebook, en la misma carpeta que tu `pipeline_proyecto.py` (`psets/proyecto/modelado/`), que importe de ahí la preparación y la división (`from pipeline_proyecto import cargar_y_dividir, construir_preparacion`) en vez de copiarlas, y que entrene:

- Una línea base. Elige la que corresponde a tu problema y justifícala abajo: `DummyRegressor` o `DummyClassifier`, o una regla del dominio (por ejemplo, "mañana igual que hoy" si predices una serie en el tiempo).
- Un modelo lineal (`Ridge` si es regresión, `LogisticRegression` si es clasificación), con la regularización que haga falta.
- Un ensamblaje (`RandomForestRegressor`, `GradientBoostingRegressor` o sus versiones `Classifier`).

### Entregable 2: `resultados_proyecto.csv`

Una fila por modelo, con la métrica de tu proyecto en entrenamiento y en prueba, la brecha y los segundos de entrenamiento, escrita por el notebook. Antes de hacer commit, reinicia el kernel y corre todo: la tabla tiene que salir de una corrida completa, no de celdas corridas en momentos distintos.

### Entregable 3: respuestas

**¿Cuál es tu línea base, y por qué esa y no otra?**

Un clasificador que asigna la prevalencia a todos los pares establece el AP de referencia sin información de las variables. [Notebook del proyecto](../proyecto_aplicado/modelado/modelos_proyecto.ipynb)

**¿Alguno de tus modelos se sobreajusta? Muestra la evidencia con números de tu tabla.**

En la muestra funcional, el bosque libre obtuvo AP 0,3140 en entrenamiento y 0,2653 en validación interna, brecha 0,0487.

**¿Qué regularización aplicaste (o por qué no hizo falta), y qué cambió en la tabla?**

Con al menos diez pares por hoja, el AP de entrenamiento bajó a 0,2740 y el de validación subió a 0,2731. La brecha cayó a 0,0009.

**¿Cuánto mejora tu mejor modelo a la línea base?**

El mejor AP de validación interna en esta muestra superó al prior en 0,0731 puntos. [Resultados reproducibles](../proyecto_aplicado/modelado/resultados_proyecto.csv)

## Antes de la próxima sesión

**Lectura:** ["Machine Learning vs LLM: Differences, Applications & Impact"](https://www.neuralconcept.com/post/ml-vs-llm-key-differences-applications-engineering-impact), Neural Concept.

Para estimar la tarifa de un viaje, podrías entrenar un ensamblaje, entrenar una red neuronal o escribirle a un LLM los datos del viaje y pedirle un número. ¿Qué tendrías que medir de cada opción, además del error, para decidir cuál usar en la app de taxis?

Mediría tiempo de entrenamiento, latencia por viaje, costo mensual al volumen esperado, capacidad de auditar una cotización y estabilidad para solicitudes repetidas.
