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

### Ensamblajes

| Ensamblaje | Cómo se entrena | Qué reduce |
|---|---|---|
| Bosque aleatorio (bagging) | Árboles independientes, cada uno con una muestra distinta, y se promedian | Varianza |
| Gradient boosting | Árboles pequeños en serie, cada uno corrige el error de los anteriores | Sesgo |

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

**1.** Un modelo de demanda tiene MAPE de 2% en entrenamiento y 31% en validación. La línea base tiene 24%. ¿Qué haces primero?

- A) Llevarlo a producción, porque aprendió bien los datos.
- B) Regularizarlo: memorizó, y hoy es peor que la línea base.
- C) Agregar capas, porque le falta capacidad.
- D) Medirlo de nuevo en entrenamiento con otra semilla.

<details><summary>Respuesta</summary>

**B.** La brecha muestra sobreajuste. Más capacidad la agranda.

</details>

**2.** Ana reporta un MAE de 53 y Pablo uno de 35, con el mismo modelo. La huella de los datos es distinta. ¿Quién ganó?

- A) Pablo, porque su error es menor.
- B) Ana, porque registró primero su corrida.
- C) No se sabe: midieron con datos distintos.
- D) Ninguno, porque el MAE no sirve para comparar.

<details><summary>Respuesta</summary>

**C.** Pablo pudo haber quitado los casos difíciles. Hay que medir los dos modelos con los mismos datos.

</details>

**3.** ¿Por qué el gradient boosting entrena sus árboles en serie y no en paralelo, como el bosque?

- A) Porque cada árbol aprende del error que dejaron los anteriores.
- B) Porque cada árbol usa una muestra distinta de filas.
- C) Porque así el modelo ocupa menos memoria.
- D) Porque los árboles del bosque son más pequeños.

<details><summary>Respuesta</summary>

**A.** El segundo árbol necesita las predicciones del primero. En el bosque ningún árbol depende de otro.

</details>

**4.** Una regresión con interacciones de grado 3 pasa de 25 a 3275 columnas y tiene 1840 filas. ¿Qué esperas?

- A) Error alto en los dos, porque el modelo es muy simple.
- B) Error bajo en entrenamiento y enorme en validación.
- C) El mismo error que con 25 columnas en los dos.
- D) Un modelo que no se puede entrenar.

<details><summary>Respuesta</summary>

**B.** Con más columnas que filas hay infinitas soluciones que calzan casi perfecto con el entrenamiento. Ridge elige una con coeficientes pequeños.

</details>

**5.** En el registro están los hiperparámetros, el MAE y el modelo guardado. ¿Qué falta para repetir el entrenamiento?

- A) Nada, porque el modelo guardado ya contiene todo.
- B) El nombre de quien lanzó la corrida y la hora.
- C) Una captura de pantalla de la tabla de resultados.
- D) La versión de los datos, la división y el commit del código.

<details><summary>Respuesta</summary>

**D.** El modelo guardado sirve para predecir. Para volver a entrenarlo hay que saber con qué datos y con qué código se hizo.

</details>

**6.** Un árbol tiene MAE de 40 en entrenamiento y de 80 en validación. Lo limitas y queda en 60 y 75. ¿Mejoró?

- A) Sí, porque se equivoca menos con datos que no vio.
- B) No, porque el error de entrenamiento subió de 40 a 60.
- C) No, porque la suma de los dos errores aumentó.
- D) Sí, porque los dos errores se parecen y eso basta.

<details><summary>Respuesta</summary>

**A.** La validación decide. Una brecha pequeña con los dos errores altos tampoco sirve.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada, y una captura de MLflow con las cuatro corridas del ejercicio 2.
