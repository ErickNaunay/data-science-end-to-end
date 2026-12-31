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

**1.** Un hospital compara dos modelos que estiman la espera en minutos. Usa validación cruzada de 10 pliegues, repetida 10 veces. La diferencia promedio de MAE es de 0.8 minutos y la desviación de las 100 diferencias es de 2.0. El valor crítico al 5% es 1.98. ¿Qué concluyes con la prueba t corregida?

- A) t = 0.40: queda demostrado que los dos modelos tienen el mismo error.
- B) t = 1.15: no hay evidencia suficiente para decir que un modelo es mejor que el otro.
- C) t = 2.40: hay evidencia de que el segundo es mejor, aunque por poco margen.
- D) t = 4.00: hay evidencia de que el segundo modelo es mejor que el primero.

<details><summary>Respuesta</summary>

**B.** Con 10 pliegues, la validación es 1/9 del entrenamiento. El error estándar es la raíz de (1/100 + 1/9) × 2.0², que da 0.70, y t = 0.8 / 0.70 = 1.15. El 4.00 sale de la prueba común, que trata las 100 diferencias como independientes. No encontrar una diferencia tampoco demuestra que sean iguales.

</details>

**2.** Un analista compara su modelo favorito con otros cinco. Hace una prueba al 5% con cada uno. En una obtiene p = 0.03 y escribe: "Mi modelo es significativamente mejor que el B". ¿Qué le observas?

- A) Que debe promediar los cinco valores p, y afirmarlo solo si el promedio es menor que 0.05.
- B) Que debe repetir las cinco pruebas con más pliegues, hasta que todas den menos de 0.05.
- C) Que con cinco pruebas es más fácil ganar una por azar, y hay que exigir p menor que 0.01.
- D) Que está bien, porque 0.03 es menor que 0.05 y cada comparación es independiente de las otras.

<details><summary>Respuesta</summary>

**C.** Con cinco pruebas independientes al 5%, la probabilidad de al menos un falso positivo es 1 − 0.95⁵ = 23%. La corrección de Bonferroni divide 0.05 para 5. Repetir hasta que salga es otra forma de buscar el azar.

</details>

**3.** El modelo A se evaluó con `KFold(shuffle=True, random_state=1)` y el modelo B con `random_state=2`. Alguien resta los errores pliegue por pliegue y aplica una prueba pareada. ¿Cuál es el problema?

- A) La semilla cambia los hiperparámetros de cada modelo, así que ya no son los que se querían comparar.
- B) Hay que usar la prueba común y no la corregida cuando las semillas son distintas.
- C) La validación cruzada con mezcla no permite calcular la desviación de las diferencias.
- D) Los pliegues de A y de B tienen filas distintas, así que la resta no compara los mismos casos.

<details><summary>Respuesta</summary>

**D.** Una prueba pareada quita la dificultad de cada caso porque los dos modelos lo ven. Si las filas son distintas, la resta mezcla qué modelo es mejor con qué grupo era más fácil. Se usa el mismo objeto de división para los dos.

</details>

**4.** El modelo nuevo ahorra entre −120 y 480 dólares al mes en devoluciones, con un intervalo del 95%. El valor central es 180. Mantenerlo cuesta 300 dólares más al mes que el actual. ¿Qué recomiendas?

- A) Conservar el actual: el ahorro puede ser cero, y el valor central no cubre los 300 dólares.
- B) Conservar el actual: el intervalo demuestra que el modelo nuevo es peor.
- C) Cambiar al nuevo: el promedio es de 180 dólares, y un ahorro positivo justifica el cambio.
- D) Cambiar al nuevo: la mayor parte del intervalo es positiva y puede ahorrar hasta 480.

<details><summary>Respuesta</summary>

**A.** El costo de 300 es seguro y el ahorro no. Con el valor central, el cambio pierde 120 dólares al mes. El intervalo incluye el 0, así que tampoco demuestra que el nuevo sea peor: solo que no se sabe.

</details>

**5.** Con 2 millones de transacciones, el modelo B ahorra entre 0.01 y 0.03 dólares por transacción, con un intervalo del 95%. Antes de empezar, Finanzas dijo que un cambio de modelo vale la pena desde 0.05. ¿Qué decides?

- A) No cambiar: un intervalo tan angosto indica que hubo un error en el cálculo.
- B) No cambiar: el ahorro existe, pero ni el mejor caso llega a lo que pidió Finanzas.
- C) Cambiar: con 2 millones de transacciones, hasta un centavo suma 20 000 dólares.
- D) Cambiar: el intervalo no incluye el 0, así que el modelo B es mejor.

<details><summary>Respuesta</summary>

**B.** Que una diferencia sea estadísticamente significativa quiere decir que existe. Que valga la pena depende del costo de cambiar, y Finanzas ya puso ese límite. Si los 20 000 dólares cambian la conversación, se discute el límite antes del próximo experimento.

</details>

**6.** Evalúas un modelo con 4000 pedidos de 40 clientes, unos 100 por cliente. Los pedidos de un mismo cliente se parecen mucho. Calculas un intervalo con bootstrap y sorteas pedidos sueltos. ¿Qué pasa con ese intervalo?

- A) Sale demasiado angosto. Hay que sortear clientes, con todos sus pedidos.
- B) Sale correcto. Con 4000 pedidos, el parecido entre ellos deja de importar.
- C) Sale demasiado ancho. Hay que sortear menos pedidos en cada repetición.
- D) Sale demasiado angosto. Hay que aumentar de 1000 a 10 000 las repeticiones.

<details><summary>Respuesta</summary>

**A.** Cien pedidos parecidos dan casi la misma información que unos pocos. Al sortearlos sueltos, parece que tienes 4000 casos independientes y en realidad tienes 40. Más repeticiones calculan mejor el mismo intervalo equivocado.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
