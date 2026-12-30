# 11.2 Selección del modelo ganador

> Objetivo: decidir con pruebas estadísticas si un modelo es mejor que otro y dejar esa decisión registrada.

**Lectura previa:** ["Model Evaluation, Model Selection, and Algorithm Selection in Machine Learning"](https://arxiv.org/abs/1811.12808), Sebastian Raschka, 2018. Lee las secciones 4.8 a 4.11. Busca por qué la prueba t común encuentra diferencias que no existen.

**Referencias:**

- [Statistical comparison of models using grid search (scikit-learn), con la prueba corregida](https://scikit-learn.org/stable/auto_examples/model_selection/plot_grid_search_stats.html)
- [Inference for the Generalization Error (Nadeau y Bengio, 2003)](https://link.springer.com/article/10.1023/A:1024068626366)

## Contexto

En las clases 10.2 y 11.1 registraste varios modelos y te quedaste con dos finalistas. El que tiene menos error en una división puede perder en otra. Antes de elegir, responde dos preguntas:

| Pregunta | Datos | Prueba |
|---|---|---|
| Si entreno otra vez con datos parecidos, ¿este algoritmo sigue ganando? | Entrenamiento, con validación cruzada repetida | Prueba t pareada corregida |
| Con el modelo que ya entrené, ¿cuánto puede cambiar la diferencia con otros casos? | Conjunto de prueba, una sola vez | Bootstrap pareado |

### Prueba t pareada corregida

Mides a los dos modelos en los mismos pliegues y calculas una diferencia por pliegue. La prueba t común supone que esas diferencias son independientes. No lo son, porque los pliegues comparten casi todos sus datos de entrenamiento. La corrección de Nadeau y Bengio agranda el error estándar:

```
error estándar = raíz( (1/n + n_validación / n_entrenamiento) × varianza de las diferencias )
```

Con 5 pliegues repetidos 5 veces, `1/n` es 0.04 y la corrección suma 0.25. La prueba común usa solo el 0.04, y por eso declara ganadores de más.

Un p-valor alto no demuestra que los modelos sean iguales: dice que no tienes evidencia para separarlos. Si comparas al favorito contra varios modelos, divide el 0.05 para el número de comparaciones (Bonferroni).

### Bootstrap pareado

Sorteas las filas de la prueba con reemplazo miles de veces y recalculas la diferencia. Los percentiles 2.5 y 97.5 forman el intervalo de confianza del 95%. En cada sorteo usas las mismas filas para los dos modelos. Sirve para el MAE, el recall o el costo en dólares.

Si ajustas algo después de ver la prueba, esa prueba ya no sirve para decidir.

### Decisión

Fija la diferencia mínima que le importa al negocio antes de mirar los resultados. Un modelo gana si pasa las dos pruebas y llega a esa diferencia. Si no, es un empate, y se queda el más barato, rápido y fácil de explicar.

## Preparación

Los notebooks están en [`starter/`](./starter/) y corren completos sin resolver. Comprueba que el servidor de MLflow responde:

```
bash .devcontainer/mlflow-server.sh
```

## Ejercicio 1: red neuronal o gradient boosting

**Notebook:** [`ejercicio1_red_o_boosting.ipynb`](./starter/ejercicio1_red_o_boosting.ipynb), con las tarifas de taxis.

1. Mide a los dos finalistas y a la fórmula actual en 25 pliegues (`TODO 1`).
2. Calcula la prueba t común y escribe la corregida como función (`TODO 2`).
3. Mide a los tres en las dos últimas semanas y calcula los intervalos con bootstrap pareado (`TODO 3`).
4. Convierte la diferencia a dólares al mes y aplica la regla de decisión (`TODO 4`).
5. Registra a los dos finalistas con los alias `champion` y `challenger`, y carga el `champion` para comprobar que da el mismo error (`TODO 5`).

## Ejercicio 2: prueba t corregida con los pagos

**Notebook:** [`ejercicio2_prueba_t_corregida.ipynb`](./starter/ejercicio2_prueba_t_corregida.ipynb). Un compañero dice que un modelo de fraude le gana a otro con p = 0.0007. Revisa si tenía razón.

1. Arma el esquema: 5 pliegues estratificados, repetidos 5 veces.
2. Evalúa los dos modelos en los mismos pliegues, con el costo por pago.
3. Repite la prueba t común que hizo tu compañero.
4. Escribe la prueba corregida como función y aplícala.
5. Úsala para comparar el gradient boosting con la regla que Riesgos aplica hoy.

## Ejercicio 3: bootstrap, costo y registro

**Notebook:** [`ejercicio3_bootstrap_y_registro.ipynb`](./starter/ejercicio3_bootstrap_y_registro.ipynb). Mide a los finalistas de fraude en las dos últimas semanas y decide cuál va a producción.

1. Calcula el costo de cada pago de la prueba con los dos modelos.
2. Completa la función del bootstrap pareado.
3. Calcula dos intervalos: regla contra gradient boosting, y entre los dos modelos.
4. Convierte el primer intervalo a dólares al mes y elige al ganador.
5. Registra a los dos finalistas con los alias `champion` y `challenger`. Carga el `champion` y comprueba que da el mismo costo.

La última celda de los ejercicios 2 y 3 dice `OK` o `revisa` por cada paso.

## Preguntas

**1.** Un hospital compara dos modelos que estiman minutos de espera. Usa 10 pliegues repetidos 10 veces. La diferencia promedio de MAE es 0.8 minutos y la desviación estándar de las 100 diferencias es 2.0. El valor crítico al 5% es 1.98. ¿Qué concluyes con la prueba corregida?

- A) t = 4.00; la diferencia es significativa y el segundo modelo gana.
- B) t = 1.15; no hay evidencia suficiente para separar a los modelos.
- C) t = 0.40; los dos modelos tienen exactamente el mismo error.
- D) t = 2.40; la diferencia es significativa, aunque por poco margen.

<details><summary>Respuesta</summary>

**B.** Con 10 pliegues, la validación es 1/9 del entrenamiento. El error estándar es raíz((1/100 + 1/9) × 4) = 0.70, y t = 0.8 / 0.70 = 1.15. La A sale de la prueba común: 2.0 / 10 = 0.20 y t = 4.00. La C además confunde falta de evidencia con igualdad.

</details>

**2.** Un analista compara al favorito contra otros cinco modelos, con cinco pruebas al 5%. Encuentra una con p = 0.03 y la reporta como victoria. ¿Qué corrección corresponde?

- A) Aumentar las repeticiones hasta que las cinco pruebas bajen de 0.05.
- B) Promediar los cinco p-valores y comparar ese promedio con 0.05.
- C) Reportar solo esa prueba, porque las otras cuatro no son relevantes.
- D) Exigir p menor que 0.01 en cada una, porque hizo cinco comparaciones.

<details><summary>Respuesta</summary>

**D.** Con cinco pruebas al 5%, la probabilidad de al menos un falso positivo puede llegar cerca del 23%. Bonferroni divide 0.05 para 5 y pide 0.01. Con ese límite, 0.03 no alcanza.

</details>

**3.** El modelo A se evaluó con `KFold(shuffle=True, random_state=1)` y el modelo B con `random_state=2`. Alguien resta los puntajes pliegue por pliegue y aplica una prueba pareada. ¿Cuál es el problema?

- A) Los pliegues no coinciden, así que cada resta compara modelos sobre filas distintas.
- B) La semilla cambia los hiperparámetros, así que ya no son los mismos modelos.
- C) La validación cruzada mezclada no permite calcular la varianza de las diferencias.
- D) Con semillas distintas hay que usar la prueba común en lugar de la corregida.

<details><summary>Respuesta</summary>

**A.** Una prueba pareada necesita que los dos modelos se midan sobre los mismos casos. Si los pliegues son distintos, la resta mezcla la diferencia entre modelos con la dificultad de cada grupo de filas.

</details>

**4.** La prueba corregida entre dos modelos de demanda da p = 0.37. ¿Qué frase puedes escribir en el informe?

- A) Los dos modelos tienen el mismo desempeño con una confianza del 63%.
- B) Hay un 37% de probabilidad de que el primer modelo sea el mejor.
- C) Con estos datos no hay evidencia suficiente para preferir a uno por su error.
- D) El segundo modelo queda descartado porque no alcanzó la significancia.

<details><summary>Respuesta</summary>

**C.** El p-valor supone que no hay diferencia y mide qué tan raro sería ver una como la observada. No es la probabilidad de que un modelo sea mejor ni prueba que sean iguales.

</details>

**5.** El modelo nuevo reduce el costo mensual de devoluciones entre -120 y 480 dólares (intervalo bootstrap del 95%). Mantenerlo cuesta 300 dólares más al mes que el actual. ¿Qué recomiendas?

- A) Cambiar al nuevo, porque la mayor parte del intervalo es favorable.
- B) Cambiar al nuevo, porque su mejor caso cubre lo que cuesta mantenerlo.
- C) Conservar el actual, porque el ahorro no está demostrado y el costo sí.
- D) Conservar el actual, porque el intervalo prueba que el nuevo es peor.

<details><summary>Respuesta</summary>

**C.** El intervalo incluye el 0, así que no puedes asegurar que ahorre. En un empate gana el más barato de operar. La D exagera: el intervalo tampoco demuestra que el nuevo sea peor.

</details>

**6.** Con 2 millones de transacciones, el intervalo de la diferencia es de 0.01 a 0.03 dólares por transacción a favor del modelo B. Antes del experimento, Finanzas fijó 0.05 como diferencia mínima. ¿Qué decides?

- A) No cambiar: la diferencia existe, pero no llega a lo que le importa al negocio.
- B) No cambiar: un intervalo tan angosto indica que hubo un error en el cálculo.
- C) Cambiar: el intervalo no incluye el 0, y eso basta para tomar la decisión.
- D) Cambiar: con 2 millones de filas, la diferencia mínima deja de ser necesaria.

<details><summary>Respuesta</summary>

**A.** Con muchos datos, hasta una diferencia muy pequeña es significativa. La significancia dice que la diferencia existe. La diferencia mínima dice si vale la pena.

</details>

**7.** Un equipo revisó el conjunto de prueba después de cada una de 12 rondas de ajuste y se quedó con la mejor. Reporta el intervalo bootstrap de esa ronda. ¿Qué falla?

- A) El bootstrap necesita al menos 30 rondas para que el intervalo sea válido.
- B) El intervalo debe calcularse con las 12 rondas juntas, no solo con la mejor.
- C) Nada: el conjunto de prueba nunca se usó para entrenar ninguno de los modelos.
- D) La prueba participó en la elección, y el resultado va a salir optimista.

<details><summary>Respuesta</summary>

**D.** Elegir según la prueba es otra forma de ajustar el modelo a ella. Las rondas se comparan con validación cruzada sobre el entrenamiento. Para medir al ganador hacen falta datos que nadie haya mirado.

</details>

**8.** La prueba tiene 4000 pedidos de 40 clientes, unos 100 por cliente. Los pedidos de un mismo cliente se parecen mucho. Si sorteas pedidos sueltos en el bootstrap, ¿qué pasa con el intervalo?

- A) Sale demasiado ancho; hay que sortear menos pedidos en cada repetición.
- B) Sale demasiado angosto; hay que sortear clientes completos con sus pedidos.
- C) Sale centrado en 0; hay que sortear por separado los pedidos de cada modelo.
- D) Sale correcto; con 4000 pedidos, la relación entre ellos deja de importar.

<details><summary>Respuesta</summary>

**B.** Tienes 40 clientes independientes, no 4000 observaciones independientes. Sortear pedidos sueltos hace parecer que hay más información de la que tienes. Se sortea la unidad que sí es independiente.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
