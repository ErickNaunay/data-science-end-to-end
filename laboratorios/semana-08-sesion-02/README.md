# Semana 8, Sesión 2: Exploración y visualización de datos

> Objetivo de la sesión: explorar el dataset de tu proyecto con estadística descriptiva y visualizaciones para identificar patrones, outliers y supuestos que romperían un modelo antes de entrenarlo.

**Lectura previa de esta sesión:** ["A Data Scientist's Essential Guide to Exploratory Data Analysis"](https://towardsdatascience.com/a-data-scientists-essential-guide-to-exploratory-data-analysis-25637eee0cf6/), Towards Data Science.

**Referencia de esta sesión:** [Machine Learning Zoomcamp, Módulo 1 (DataTalksClub)](https://github.com/DataTalksClub/machine-learning-zoomcamp).

## Requisitos antes de esta sesión

pandas y matplotlib ya vienen en el Codespace. En tu laptop, instálalos con `pip install -r requirements.txt` desde la raíz del repositorio. Verifica con:

```
python3 -c "import matplotlib; print(matplotlib.__version__)"
```

Los laboratorios de hoy son notebooks de Jupyter, como el diagnóstico de la Semana 4: cada gráfico aparece debajo de la celda que lo dibuja. Una exploración se lee para decidir qué hacer con los datos; por eso va en un notebook y no en un script.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué preguntas responde la exploración de datos antes de entrenar cualquier modelo?**

¿Qué representa cada fila, qué valores y faltantes aparecen, qué observaciones se repiten y qué relaciones requieren explicación? Miriam Santos propone contrastar estas observaciones antes de elegir las transformaciones del modelo. [Artículo de la autora](https://www.kdnuggets.com/2023/06/data-scientist-essential-guide-exploratory-data-analysis.html)

**El artículo distingue la exploración de una sola variable de la exploración de la relación entre dos. ¿Qué herramienta propone para cada una?**

Un histograma muestra la distribución de una variable numérica. Para dos variables numéricas, una dispersión permite detectar bandas y grupos que un único coeficiente de correlación ocultaría.

## Pregunta de apertura

Entrenas un modelo que predice la tarifa de un viaje en taxi. Sin que lo sepas, 15 de los 3000 viajes tienen una tarifa de 999.99 por un error de captura. ¿Qué le pasa al modelo? ¿Lo notarías mirando solo su resultado final?

Los 15 errores elevarían el promedio y tendrían mucho peso en una pérdida cuadrática. Un único error promedio de prueba podría disimularlos. Revisaría los casos de mayor residuo y la distribución de tarifas.

## Ejercicio 1: resumen, distribución y atípicos

Notebook: [`starter/ejercicio1_explorar.ipynb`](./starter/ejercicio1_explorar.ipynb), sobre [`starter/viajes_taxi.csv`](./starter/viajes_taxi.csv): 3000 viajes en taxi de Nueva York, con fecha y hora de inicio, zona de origen y de destino, distancia, duración, pasajeros, método de pago, tarifa y propina. Ya lee el archivo y arma los gráficos; faltan 4 `TODO`. Córrelo completo una vez antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1), antes de ver la solución:** en `describe()`, ¿qué dos valores de la tabla te harían sospechar de un error sin necesidad de graficar nada?

Señales que buscaría en el resumen: un máximo de tarifa muy alejado del cuartil superior y una duración mínima negativa. Observados: USD 999,99 y −74 minutos.

**Respuesta 2 (TODO 2):** mira el histograma después del TODO 2. ¿Por qué casi todo el histograma queda comprimido a la izquierda?

Las 15 tarifas de USD 999,99 estiran el eje horizontal. Con 50 barras de igual ancho, gran parte de los viajes ocupa los primeros intervalos.

**Respuesta 3 (TODO 3 y 4):** la regla del IQR marca más de 300 viajes con tarifa atípica. ¿Esperas que todos sean errores? ¿Cómo lo averiguarías?

Contrastaría los atípicos con su ruta, distancia y duración. Una banda horizontal asociada a la misma ruta apunta a una regla tarifaria legítima.

**Lo que confirmó la salida, TODO por TODO:**

Q1 = 13,99, Q3 = 32,5525 e IQR = 18,5625. El límite superior de 60,39625 marca 334 viajes. Hay 15 errores de USD 999,99, 302 tarifas de USD 70 y 17 tarifas altas adicionales. También hay 10 duraciones negativas. Al quitar únicamente los dos errores confirmados quedan 2.975 viajes.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Pendiente de la votación individual en clase. Las opciones A–D no están en el enunciado.

**Tu razonamiento:**

Pendiente del enunciado y de la opción elegida en clase.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Pendiente de discusión en pareja.

## Ejercicio 2: relaciones entre variables

Solo o en pareja. Notebook: [`starter/ejercicio2_relaciones.ipynb`](./starter/ejercicio2_relaciones.ipynb), sobre el mismo `viajes_taxi.csv`. Quita solo los errores que el Ejercicio 1 ya confirmó y completa los 5 `TODO`: dispersión de distancia contra tarifa, propina por método de pago, correlaciones con la tarifa, y pasajeros vacíos o en 0. La última celda imprime una comprobación por TODO: completa los 5 hasta que todas digan `OK`.

**Hallazgo 1: qué muestra el gráfico de distancia contra tarifa, además de la tendencia general.**

La correlación distancia–tarifa es 0,960. Se distinguen 300 puntos a USD 70 en distintas distancias y 25 viajes con distancia registrada como cero. Conviene identificar la ruta fija y tratar la distancia cero como dato por revisar.

**Hallazgo 2: qué pasa con la propina según el método de pago, y si crees que describe a los pasajeros o al sistema que registra los datos.**

Los 888 pagos en efectivo registran cero propina. Los 2.027 pagos con tarjeta registran una media de USD 4,73 y ninguno tiene propina cero. Otros 60 viajes carecen de método. El registro electrónico podría omitir propinas en efectivo; esta tabla no permite conocer cuánto entregaron esos pasajeros.

**Hallazgo 3: la duración tiene una correlación con la tarifa tan alta como la distancia. Si el modelo tiene que estimar la tarifa en el momento en que alguien pide el taxi, ¿puede usar la duración?**

La duración final tiene correlación 0,956, pero se conoce al terminar el viaje. Para una cotización usaría la distancia estimada de la ruta y la hora de solicitud. Hay 119 conteos de pasajeros vacíos y 19 en cero que merecen tratamiento explícito.

## Ejercicio 3: explora el dataset de tu proyecto

Usa el archivo que tu pipeline de la Semana 7 deja listo para modelar. Copia la plantilla [`plantilla-eda/explorar_proyecto.ipynb`](./plantilla-eda/explorar_proyecto.ipynb) a `psets/proyecto/modelado/`: el notebook es tu entregable, con el código, lo que mostró y lo que concluyes en el mismo lugar.

### Paso 1: resumen y variable objetivo (5 minutos)

Reemplaza la ruta del archivo y el nombre de la columna que tu modelo va a predecir. Corre los pasos 1 a 3: filas, columnas, faltantes por columna, la distribución del objetivo y cuántos atípicos marca el IQR.

### Paso 2: relaciones (10 minutos)

Completa el paso 4: la relación entre tu objetivo y la variable que esperas que más influya.

### Paso 3: tres hallazgos que afectarían el modelado (10 minutos)

En el paso 5 del notebook, para cada hallazgo: una celda de código con el número o el gráfico que lo confirma, y debajo, en la celda de texto, qué encontraste y qué cambia en el modelo por su causa (una fila que quitas, una columna que no puedes usar, una variable que hay que transformar). Antes de hacer commit, reinicia el kernel y corre todo.

**Ruta de tu notebook de exploración en tu fork:**

Adaptación de la ruta oficial de los ejercicios 3 a `laboratorios/proyecto_aplicado/`. Configura `GRANTMATCH_ROOT` con la raíz del clon de GrantMatch antes de abrir el kernel. Se verificó la muestra de 400 publicaciones, 7.700 pares y 1.540 vínculos positivos. [Notebook de exploración](../proyecto_aplicado/modelado/explorar_proyecto.ipynb)

## Antes de la próxima sesión

**Lectura:** ["Feature Engineering that Makes Business Sense"](https://towardsdatascience.com/feature-engineering-that-makes-business-sense-419b9403236e/), Towards Data Science.

La tarifa fija de JFK y la hora del día no existen como columnas del dataset de taxis. ¿Cómo le darías esa información a un modelo?

Construiría un indicador de ruta entre JFK y Manhattan, en ambos sentidos. Extraería la hora local y la representaría con seno y coseno; añadiría un indicador de hora pico laborable.
