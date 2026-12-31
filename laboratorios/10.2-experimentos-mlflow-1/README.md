# 10.2 Experimentos con MLflow I: línea base y ensamblajes

> Objetivo: comparar una línea base con varios ensamblajes, reconocer el sobreajuste y registrar cada corrida para poder repetirla.

**Lectura previa:** ["A Few Useful Things to Know About Machine Learning"](https://cacm.acm.org/research/a-few-useful-things-to-know-about-machine-learning/), Pedro Domingos, Communications of the ACM, 2012. Lee "It's Generalization that Counts", "Overfitting Has Many Faces" y "Learn Many Models, Not Just One".

**Referencia:** [MLflow Tracking](https://mlflow.org/docs/latest/ml/tracking/).

## Contexto

### Línea base

Es el modelo más simple posible: predecir siempre la mediana, o usar la regla que la empresa ya tiene. Fija el error que hay que mejorar. Sin ella, un MAE de 1.24 no dice nada.

### Sobreajuste

| Entrenamiento | Validación | Diagnóstico | Qué hacer |
|---|---|---|---|
| Error alto | Error alto | Modelo muy simple | Más capacidad o mejores features |
| Error muy bajo | Error alto | Sobreajuste | Regularizar, más datos, menos columnas |
| Error bajo | Error parecido | Bien | Comparar con otros modelos |

Regularizar es limitar el modelo a propósito: menos profundidad en un árbol, o un castigo a los coeficientes grandes en una regresión (Ridge). El error de entrenamiento sube y el de validación baja.

En una regresión hay dos castigos. L2 (Ridge) mantiene pequeños todos los coeficientes. L1 (Lasso) lleva algunos a cero y deja menos columnas.

### Ensamblajes

| Ensamblaje | Cómo se entrena | Qué reduce |
|---|---|---|
| Bosque aleatorio (bagging) | Árboles independientes, cada uno con una muestra distinta, y se promedian | Varianza |
| Gradient boosting | Árboles pequeños en serie, cada uno corrige el error de los anteriores | Sesgo |

Más árboles no hacen daño en un bosque, porque se promedian. En un boosting sí: después de cierto punto, los árboles nuevos corrigen ruido. Por eso se detiene cuando la validación deja de mejorar.

### Registro de experimentos

Una corrida de MLflow guarda parámetros, métricas, etiquetas y artefactos. Para que otra persona pueda repetirla hacen falta cinco cosas:

1. El código, con su commit.
2. Los datos, con su huella.
3. La división, con su fecha de corte o su semilla.
4. Los hiperparámetros, con la semilla del modelo.
5. Las versiones de las librerías.

Dos corridas se comparan solo si usan los mismos datos, la misma división y la misma métrica.

Cada vez que corres un notebook, el registro agrega corridas nuevas con los mismos nombres. Para elegir, se deja la más reciente de cada nombre.

## Preparación

En el Codespace, el servidor de MLflow ya corre en el puerto 5050. Si no responde:

```
bash .devcontainer/mlflow-server.sh
```

Si una celda que usa MLflow tarda cerca de un minuto y termina con `Connection refused`, el servidor no está corriendo: usa ese comando.

En tu computador, levántalo con Docker:

```
cd laboratorios/10.2-experimentos-mlflow-1/starter
docker compose up -d
export MLFLOW_TRACKING_URI=http://localhost:5050
```

En PowerShell, la última línea es `$env:MLFLOW_TRACKING_URI = "http://localhost:5050"`. La variable vale solo en esa terminal: abre `jupyter lab` desde ahí. Si el notebook no la recibe, MLflow no da error: guarda el registro en una carpeta `mlruns/` al lado del notebook y el servidor no muestra nada. La celda del paso 1 imprime dónde está guardando.

## Ejercicio 1: tarifa de los viajes

**Notebook:** [`ejercicio1_experimentos.ipynb`](./starter/ejercicio1_experimentos.ipynb).

1. Calcula la huella de los datos (`TODO 1`).
2. Completa los parámetros de cada corrida (`TODO 2`).
3. Entrena la línea base con la mediana (`TODO 3`).
4. Compara un árbol sin límite con uno limitado (`TODO 4`), y una regresión de grado 3 con y sin Ridge.
5. Entrena un bosque y un gradient boosting. Revisa qué columnas usan más.
6. Ordena el registro por validación (`TODO 5`), deja la corrida más reciente de cada nombre, carga el mejor modelo y comprueba que da el mismo error.

Abre MLflow en el puerto 5050, selecciona dos corridas y usa **Compare**.

## Ejercicio 2: línea base y ensamblajes

**Notebook:** [`ejercicio2_linea_base_y_ensamblajes.ipynb`](./starter/ejercicio2_linea_base_y_ensamblajes.ipynb), con 2600 alquileres.

1. Divide por fecha y calcula la huella.
2. Escribe la función que entrena y registra.
3. Registra cuatro modelos.
4. Elige el mejor desde el registro, con la corrida más reciente de cada nombre.
5. Carga ese modelo y estima un departamento.

## Ejercicio 3: diagnosticar y reproducir

**Notebook:** [`ejercicio3_diagnostico_y_reproduccion.ipynb`](./starter/ejercicio3_diagnostico_y_reproduccion.ipynb), con las corridas de cuatro compañeros en `corridas.json`.

1. Diagnostica tres modelos con su error de entrenamiento y de validación.
2. Encuentra la corrida que usó otros datos.
3. Repite la corrida de Ana hasta el cuarto decimal.
4. Corrige el sobreajuste de Luis.
5. Registra la corrección.

La última celda de los ejercicios 2 y 3 dice `OK` o `revisa` por cada paso.

## Preguntas

**1.** Un modelo de demanda se equivoca 2% en entrenamiento y 31% en validación. La línea base, que repite la venta de la semana anterior, se equivoca 24%. ¿Qué diagnóstico y qué paso siguiente corresponden?

- A) Le falta capacidad: hay que agregar columnas hasta que el error de validación baje a 2%.
- B) Memorizó el entrenamiento: hay que agregar capas o árboles para que aprenda también la validación.
- C) Está listo: un 2% muestra que aprendió, y el 31% se debe a que la validación es más difícil.
- D) Memorizó el entrenamiento: hay que limitar su complejidad y, por ahora, usar la línea base.

<details><summary>Respuesta</summary>

**D.** La diferencia entre 2% y 31% es sobreajuste, y agregar capacidad la hace más grande. La línea base es gratis y se equivoca menos: hasta que el modelo la supere, no hay razón para usarlo.

</details>

**2.** Ana y Pablo entrenan el mismo modelo con los mismos hiperparámetros. Ana registra un MAE de 53 y Pablo, uno de 35. En MLflow, la huella de los datos es distinta. ¿Qué haces antes de elegir?

- A) Medir los dos modelos con las mismas filas de validación, y comparar otra vez.
- B) Promediar los dos errores, porque la diferencia viene del azar de cada división.
- C) Pedir a Ana que repita la corrida con otra semilla, para ver si llega a 35.
- D) Elegir el de Pablo, porque el modelo es el mismo y su error es menor.

<details><summary>Respuesta</summary>

**A.** Pablo pudo quitar los casos difíciles, y así cualquiera baja el error. La huella avisa que los datos cambiaron. No dice cuál de los dos modelos es mejor.

</details>

**3.** Un bosque aleatorio de 500 árboles tiene un error de validación de 41. Con 1000 árboles, el error es de 40.9. Un gradient boosting pasa de 500 a 1000 árboles y su error de validación sube de 36 a 39. ¿Qué explica la diferencia?

- A) El bosque entrena sus árboles en paralelo. El boosting los entrena en serie y acumula errores de cálculo.
- B) El bosque promedia árboles independientes. En el boosting, los últimos árboles ya corrigen ruido.
- C) El bosque ya usa todas las columnas con 500 árboles. El boosting necesita más columnas para seguir mejorando.
- D) El bosque es más preciso que el boosting, y la ventaja se nota cuando los dos tienen muchos árboles.

<details><summary>Respuesta</summary>

**B.** Agregar árboles a un promedio no lo empeora: deja de ayudar. En el boosting, cada árbol persigue lo que los anteriores no acertaron, y llega un momento en que solo queda azar. Por eso se detiene cuando la validación deja de mejorar. Con 500 árboles, además, el boosting era el mejor.

</details>

**4.** Un modelo lineal con 25 columnas tiene un error parecido y alto en entrenamiento y en validación. Alguien agrega todas las interacciones y queda con 3275 columnas para 1840 filas. ¿Qué esperas y qué harías?

- A) El mismo error en los dos, porque las interacciones se calculan con las mismas 25 columnas.
- B) Un error más bajo en los dos, porque el modelo original era demasiado simple. Lo usaría así.
- C) Un error casi nulo en los dos, porque hay más columnas que filas. Reduciría las filas.
- D) Un error casi nulo en entrenamiento y enorme en validación. Usaría L1 o L2.

<details><summary>Respuesta</summary>

**D.** El primer modelo era muy simple y el segundo puede memorizar cada fila. L2 mantiene pequeños los coeficientes y L1 deja muchos en cero. Así el modelo gana flexibilidad sin memorizar.

</details>

**5.** Un modelo registrado hace seis meses hay que entrenarlo otra vez para una auditoría. En MLflow están los hiperparámetros, el MAE y el archivo del modelo. ¿Qué falta para obtener el mismo resultado?

- A) La versión de los datos, la semilla de la división y el commit del código que lo entrenó.
- B) Las métricas del entrenamiento, porque sin ellas no se sabe si el resultado es el mismo.
- C) Nada, porque el archivo del modelo contiene los datos y los pasos con que se entrenó.
- D) El nombre de quien lanzó la corrida, porque esa persona tiene el código en su computadora.

<details><summary>Respuesta</summary>

**A.** El archivo del modelo sirve para predecir, no para repetir el entrenamiento. Con otros datos u otra división, los mismos hiperparámetros dan otro modelo. Si la única copia del código está en una computadora, ya es un problema.

</details>

**6.** Un árbol sin límite tiene un MAE de 40 en entrenamiento y de 80 en validación. Con profundidad 5 tiene 60 y 75. Con profundidad 2 tiene 90 y 91. ¿Cuál eliges?

- A) El de profundidad 2, porque es el más simple y sobreajusta menos.
- B) El de profundidad 2, porque sus dos errores casi no se diferencian.
- C) El de profundidad 5, porque es el que menos se equivoca con datos que no vio.
- D) El árbol sin límite, porque es el que más aprendió de los datos.

<details><summary>Respuesta</summary>

**C.** La decisión se toma con el error de validación: 75. El árbol de profundidad 2 no sobreajusta, pero es tan simple que se equivoca más en todo. Una diferencia pequeña entre los dos errores no sirve si los dos son altos.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada, y una captura de MLflow con las cuatro corridas del ejercicio 2.
