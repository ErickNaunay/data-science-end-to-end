# 10.2 Experimentos con MLflow I: baseline, modelos lineales y ensambladores

> Objetivo: comparar una línea base con varios ensambladores, reconocer el sobreajuste y registrar cada corrida para poder repetirla.

**Lectura previa:** ["A Few Useful Things to Know About Machine Learning"](https://cacm.acm.org/research/a-few-useful-things-to-know-about-machine-learning/), Pedro Domingos, Communications of the ACM, 2012. Lee "It's Generalization that Counts", "Overfitting Has Many Faces" y "Learn Many Models, Not Just One".

**Referencia:** [MLflow Tracking](https://mlflow.org/docs/latest/ml/tracking/).

## Contexto

### Línea base

Es la forma más simple de predecir: responder siempre la mediana, o usar la regla que la empresa ya tiene. Sirve para comparar. Si te dicen que un modelo se equivoca 1.24 dólares, no sabes si es bueno. Si la línea base se equivoca 13.77, ya lo sabes.

### Sobreajuste

Un modelo tiene sobreajuste cuando se aprende de memoria los datos de entrenamiento y falla con datos que no vio. Se nota al comparar los dos errores:

| Entrenamiento | Validación | Diagnóstico | Qué hacer |
|---|---|---|---|
| Error alto | Error alto | El modelo es muy simple | Probar uno más flexible o mejores features |
| Error muy bajo | Error alto | Sobreajuste | Limitar el modelo, conseguir más datos o quitar columnas |
| Error bajo | Error parecido | Está bien | Compararlo con otros modelos |

Limitar un modelo para que no memorice se llama regularizar. En un árbol, limitas la profundidad. En una regresión, limitas los coeficientes. Al hacerlo, el error de entrenamiento sube un poco y el de validación baja.

Hay dos formas de limitar los coeficientes. L2 (Ridge) los mantiene pequeños. L1 (Lasso) deja algunos en cero, y esas columnas ya no cuentan.

### Demasiadas columnas

Una interacción es una columna nueva que se crea multiplicando otras, como `distancia × hora_pico`. Sirve cuando el efecto de una depende de la otra. En el ejercicio 1, una regresión de grado 3 crea todas las multiplicaciones posibles de hasta tres columnas, y pasa de 25 columnas a 3275. Como hay solo 1840 viajes, la regresión puede memorizar cada uno. Por eso la comparas con Ridge y sin Ridge.

### Ensambladores

Un ensamblaje junta muchos modelos simples, casi siempre árboles, para que se equivoquen menos que uno solo.

| Ensamblaje | Cómo se entrena | Qué reduce |
|---|---|---|
| Bosque aleatorio (bagging) | Cada árbol usa una muestra distinta de los datos, y al final se promedian | Varianza: cuánto cambia el modelo si cambian los datos |
| Gradient boosting | Árboles pequeños, uno después de otro. Cada uno corrige lo que falló el anterior | Sesgo: lo que un modelo muy simple no alcanza a aprender |

En un bosque puedes agregar árboles sin problema, porque se promedian. En un boosting, no: llega un momento en que los árboles nuevos ya no aprenden nada útil y empiezan a memorizar. Por eso se detiene cuando el error de validación deja de bajar.

### Registro de experimentos

En MLflow, cada entrenamiento se guarda como una corrida, con sus parámetros, sus métricas y el modelo. Para que otra persona pueda repetirla, tienes que guardar cinco cosas:

1. El código, con su commit.
2. Los datos, con su huella: un código que cambia si cambia algo en el archivo.
3. Cómo dividiste los datos: la fecha de corte o la semilla.
4. Los hiperparámetros, con la semilla del modelo.
5. Las versiones de las librerías.

Puedes comparar dos corridas solo si usan los mismos datos, divididos igual, y la misma métrica.

Si corres el notebook varias veces, en MLflow quedan varias corridas con el mismo nombre. Al elegir, usa solo la más reciente de cada una.

### Fórmulas de los modelos

| Modelo | Fórmula | Qué significa |
|---|---|---|
| Regresión lineal | y = b0 + b1 × x1 + b2 × x2 + … | Cada columna suma su valor por su coeficiente |
| Regresión logística | ln( p / (1 − p) ) = b0 + b1 × x1 + … | La misma suma da el logit de la probabilidad p |
| Ridge (L2) | minimiza el error + alpha × Σ b² | Hace pequeños los coeficientes |
| Lasso (L1) | minimiza el error + alpha × Σ \|b\| | Lleva algunos coeficientes a cero |

En la logística, si una columna sube en 1, el logit cambia siempre en la misma cantidad. La probabilidad no: cambia más cuando está cerca de 50% que cuando está cerca de 0% o de 100%. Por eso no conviene numerar categorías sin orden, como los barrios.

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

En PowerShell, la última línea es `$env:MLFLOW_TRACKING_URI = "http://localhost:5050"`. La variable solo existe en esa terminal, así que abre `jupyter lab` desde ahí. Si no lo haces, MLflow no da error: guarda todo en una carpeta `mlruns/`, al lado del notebook, y en el servidor no ves nada. La celda del paso 1 te dice dónde está guardando.

## Ejercicio 1: tarifa de los viajes

**Notebook:** [`ejercicio1_experimentos.ipynb`](./starter/ejercicio1_experimentos.ipynb).

1. Calcula la huella de los datos (`TODO 1`).
2. Completa los parámetros de cada corrida (`TODO 2`).
3. Entrena la línea base con la mediana (`TODO 3`).
4. Compara un árbol sin límite con uno limitado (`TODO 4`), y una regresión de grado 3 con Ridge y sin Ridge.
5. Entrena un bosque y un gradient boosting. Revisa qué columnas usan más.
6. Ordena el registro por validación (`TODO 5`), deja la corrida más reciente de cada nombre, carga el mejor modelo y comprueba que da el mismo error.

Abre MLflow en el puerto 5050, selecciona dos corridas y usa **Compare**.

## Ejercicio 2: baseline, modelos lineales y ensambladores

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

**1.** Un modelo estima las ventas de la próxima semana. Con los datos de entrenamiento se equivoca 2%, y con los de validación, 31%. Hoy la empresa simplemente repite la venta de la semana anterior y se equivoca 24%. ¿Qué haces?

- A) Uso el modelo, porque los datos de validación son más difíciles que los de la vida real.
- B) Sigo como hoy y simplifico el modelo, porque se aprendió los datos de memoria.
- C) Uso el modelo, porque un error de 2% muestra que aprendió bien.
- D) Hago el modelo más grande, para que también aprenda los datos de validación.

<details><summary>Respuesta</summary>

**B.** Un modelo que se equivoca 2% con lo que ya vio y 31% con lo que no vio está memorizando. Eso es sobreajuste. Si lo haces más grande, memoriza más. Por ahora, repetir la semana anterior se equivoca menos y no cuesta nada.

</details>

**2.** Ana y Pablo entrenan el mismo modelo. A Ana le sale un error de 53 y a Pablo, de 35. En MLflow ves que usaron archivos de datos distintos. ¿Con cuál modelo te quedas?

- A) Con ninguno todavía. Primero mido los dos con los mismos datos.
- B) Con el de Ana, porque su error es más alto y por eso más honesto.
- C) Con el de Pablo, porque se equivoca menos.
- D) Con el promedio de los dos, porque la diferencia es casualidad.

<details><summary>Respuesta</summary>

**A.** Pablo pudo haber quitado los casos difíciles, y así a cualquiera le baja el error. Como los datos son distintos, los dos números no se pueden comparar. MLflow lo muestra con la huella: un código que cambia si cambia el archivo.

</details>

**3.** Un bosque aleatorio pasa de 500 a 1000 árboles y su error de validación queda casi igual: de 41 a 40.9. Un gradient boosting también pasa de 500 a 1000 árboles, pero su error sube de 36 a 39. ¿Por qué al boosting le hace daño tener más árboles?

- A) Porque con más árboles necesita más columnas, y se le acaban.
- B) Porque el bosque siempre es mejor cuando hay muchos árboles.
- C) Porque los últimos árboles ya no aprenden: memorizan casualidades.
- D) Porque entrena los árboles uno por uno, y los errores de redondeo se acumulan.

<details><summary>Respuesta</summary>

**C.** En el bosque, los árboles no dependen unos de otros y sus respuestas se promedian. Agregar más deja de ayudar, pero no daña. En el boosting, cada árbol intenta corregir a los anteriores. Cuando ya no queda nada que aprender, empieza a memorizar. Por eso se detiene cuando el error de validación deja de bajar.

</details>

**4.** Una regresión lineal estima el precio de una casa con 25 columnas, como `area` y `piso`. Alguien multiplica las columnas entre sí para crear otras, como `area × piso`, y termina con 3275 columnas. Solo hay 1840 casas para entrenar. ¿Qué va a pasar?

- A) Se va a equivocar casi nada en los dos, porque tiene más información.
- B) No se va a poder entrenar, porque hay más columnas que casas.
- C) Se va a equivocar igual que antes, porque las columnas nuevas salen de las mismas 25.
- D) Se va a equivocar casi nada en entrenamiento y muchísimo en validación.

<details><summary>Respuesta</summary>

**D.** Con más columnas que casas, la regresión puede memorizar el precio de cada una. Con una casa nueva falla por mucho. Si quieres usar esas columnas, hay que limitar los coeficientes: L2 (Ridge) los mantiene pequeños y L1 (Lasso) deja muchos en cero.

</details>

**5.** Hace seis meses entrenaste un modelo, y un auditor te pide entrenarlo otra vez y llegar al mismo resultado. En MLflow guardaste los hiperparámetros, el error y el archivo del modelo. ¿Qué te falta?

- A) Más métricas, para comprobar que el resultado es el mismo.
- B) Saber qué datos usaste, cómo los dividiste y con qué versión del código.
- C) Nada, porque el archivo del modelo tiene todo lo necesario.
- D) El nombre de la persona que lo entrenó, para preguntarle cómo lo hizo.

<details><summary>Respuesta</summary>

**B.** El archivo del modelo sirve para predecir, pero no dice cómo se hizo. Los mismos hiperparámetros con otros datos, o con otra división, dan otro modelo. Por eso se guardan también la huella de los datos, la semilla y el commit.

</details>

**6.** Entrenas tres árboles de decisión. Sin límite, el error es de 40 en entrenamiento y 80 en validación. Con profundidad 5, es de 60 y 75. Con profundidad 2, es de 90 y 91. ¿Con cuál te quedas?

- A) Con el de profundidad 5, porque es el que menos se equivoca en validación.
- B) Con el que no tiene límite, porque es el que más aprendió.
- C) Con el de profundidad 2, porque sus dos errores son casi iguales y eso es lo ideal.
- D) Con el de profundidad 2, porque es el más simple.

<details><summary>Respuesta</summary>

**A.** Validación dice cómo le va con datos que no vio, y ahí el mejor es 75. El árbol de profundidad 2 no memoriza, pero es tan simple que se equivoca en todo. Que los dos errores se parezcan no sirve si los dos son altos.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada, y una captura de MLflow con las cuatro corridas del ejercicio 2.
