# 11.2 Selección del modelo ganador

> Objetivo: decidir con pruebas estadísticas si un modelo es mejor que otro y dejar esa decisión registrada.

**Lectura previa:** ["Model Evaluation, Model Selection, and Algorithm Selection in Machine Learning"](https://arxiv.org/abs/1811.12808), Sebastian Raschka, 2018. Lee las secciones 4.8 a 4.11. Busca por qué la prueba t común encuentra diferencias que no existen.

**Referencias:**

- [Statistical comparison of models using grid search (scikit-learn), con la prueba corregida](https://scikit-learn.org/stable/auto_examples/model_selection/plot_grid_search_stats.html)
- [Inference for the Generalization Error (Nadeau y Bengio, 2003)](https://link.springer.com/article/10.1023/A:1024068626366)

## Contexto

En las clases 10.2 y 11.1 registraste varios modelos y te quedaste con dos finalistas. Uno tiene menos error, pero con otra división de los datos podría ganar el otro. Antes de elegir, responde dos preguntas:

| Pregunta | Datos | Prueba |
|---|---|---|
| Si entreno otra vez con datos parecidos, ¿este algoritmo sigue ganando? | Entrenamiento, con validación cruzada repetida | Prueba t pareada corregida |
| Con el modelo que ya entrené, ¿cuánto puede cambiar la diferencia con otros casos? | Conjunto de prueba, una sola vez | Bootstrap pareado |

### Prueba t pareada corregida

Mides los dos modelos en los mismos pliegues y restas sus errores en cada uno. La prueba t dice si esas diferencias pueden ser casualidad. El problema es que la prueba t común trata cada pliegue como un experimento aparte, y no lo es: los pliegues comparten casi todos sus datos de entrenamiento. La corrección de Nadeau y Bengio lo toma en cuenta y calcula un error estándar más grande:

```
error estándar = raíz( (1/n + n_validación / n_entrenamiento) × varianza de las diferencias )
```

Con 5 pliegues repetidos 5 veces, `1/n` es 0.04 y la corrección suma 0.25. La prueba común usa solo el 0.04, y por eso dice que hay un ganador cuando no lo hay.

Si el p-valor es menor que 0.05, hay evidencia de que un modelo es mejor. Si es mayor, no tienes evidencia, y eso no demuestra que sean iguales. Si comparas tu modelo con varios, divide el 0.05 para el número de comparaciones, porque mientras más pruebas haces, más fácil es que una salga bien por suerte. Se llama corrección de Bonferroni.

### Bootstrap pareado

Sirve para saber cuánto podría cambiar la diferencia entre los dos modelos con otros datos. Tomas las filas de la prueba y sorteas una muestra del mismo tamaño, donde una fila puede salir más de una vez. Calculas la diferencia con esas filas y repites miles de veces. El rango donde cae el 95% de los resultados es el intervalo de confianza. En cada sorteo usas las mismas filas para los dos modelos. Lo puedes hacer con el MAE, el recall o el costo en dólares.

Si cambias algo del modelo después de ver el resultado de la prueba, ya no puedes usar esos mismos datos para decidir.

### Decisión

Antes de mirar los resultados, pregunta qué diferencia le importa al negocio. Un modelo gana si pasa las dos pruebas y llega a esa diferencia. Si no, es un empate, y te quedas con el más barato, el más rápido o el más fácil de explicar.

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

**1.** Un hospital compara dos modelos que estiman la espera de un paciente. Los mide 100 veces, con validación cruzada de 10 pliegues repetida 10 veces. En promedio, el segundo se equivoca 0.8 minutos menos, y esa diferencia tiene una desviación de 2.0. Con la prueba t corregida, t tiene que pasar de 1.98 para decir que uno es mejor. ¿Qué concluyes?

- A) t = 4.00. Hay evidencia de que el segundo es mejor.
- B) t = 1.15. No hay evidencia de que el segundo sea mejor.
- C) t = 4.00. Hay evidencia, pero la diferencia es muy pequeña.
- D) t = 1.15. Queda demostrado que los dos son iguales.

<details><summary>Respuesta</summary>

**B.** Con 10 pliegues, cada validación tiene 1/9 de las filas del entrenamiento. El error estándar es la raíz de (1/100 + 1/9) × 2.0², que da 0.70, y t = 0.8 / 0.70 = 1.15. El 4.00 sale con la prueba t común, que no toma en cuenta que las 100 mediciones comparten datos. Que no haya evidencia no demuestra que sean iguales.

</details>

**2.** Un analista compara su modelo con otros cinco y hace una prueba estadística con cada uno. En cuatro no hay diferencia. En una le sale p = 0.03, y escribe en el informe: "Mi modelo es mejor que el B". ¿Qué le dices?

- A) Que está bien, porque 0.03 es menor que 0.05.
- B) Que promedie los cinco p-valores y lo escriba solo si da menos de 0.05.
- C) Que repita las pruebas con más datos hasta que las cinco salgan bien.
- D) Que con cinco pruebas es fácil que una salga bien por suerte.

<details><summary>Respuesta</summary>

**D.** Si haces cinco pruebas aceptando 5% de error en cada una, la probabilidad de equivocarte en alguna es de 23%. La corrección de Bonferroni divide 0.05 para el número de pruebas: aquí hay que exigir p menor que 0.01. Repetir hasta que salga es otra forma de buscar la suerte.

</details>

**3.** Quieres comparar dos modelos con validación cruzada. Al modelo A lo mides con `KFold(shuffle=True, random_state=1)` y al B con `random_state=2`. Después restas los errores pliegue por pliegue. ¿Qué está mal?

- A) La semilla cambia los hiperparámetros, y ya no son los modelos que querías comparar.
- B) No se puede restar errores cuando los datos están mezclados.
- C) El pliegue 1 de A tiene filas distintas al pliegue 1 de B, y la resta no compara lo mismo.
- D) Nada, porque los dos modelos se midieron con 5 pliegues.

<details><summary>Respuesta</summary>

**C.** Si a un modelo le tocan filas fáciles y al otro difíciles, la resta mezcla eso con cuál es mejor. Los dos tienen que usar los mismos pliegues, es decir, la misma semilla.

</details>

**4.** Un modelo nuevo ahorra 180 dólares al mes en devoluciones. Como es una estimación, el ahorro real puede estar entre −120 y 480. Mantener el modelo nuevo cuesta 300 dólares más al mes que el de hoy. ¿Lo cambias?

- A) No, porque cuesta más de lo que espera ahorrar.
- B) Sí, porque puede ahorrar hasta 480 dólares.
- C) Sí, porque en promedio ahorra 180 dólares.
- D) No, porque el rango demuestra que el nuevo es peor.

<details><summary>Respuesta</summary>

**A.** Los 300 dólares los pagas seguro, y el ahorro esperado es de 180: pierdes 120 al mes. El rango incluye el 0, así que ni siquiera es seguro que ahorre algo. Pero eso no demuestra que sea peor.

</details>

**5.** Con 2 millones de transacciones compruebas que el modelo B ahorra entre 0.01 y 0.03 dólares por transacción. Antes de empezar, Finanzas dijo que solo vale la pena cambiar si el ahorro es de 0.05 o más. ¿Cambias al modelo B?

- A) No, porque un rango tan pequeño indica que hay un error en el cálculo.
- B) Sí, porque está comprobado que el modelo B es mejor.
- C) No. El ahorro existe, pero no llega a lo que pidió Finanzas.
- D) Sí, porque con tantas transacciones hasta un centavo es mucho dinero.

<details><summary>Respuesta</summary>

**C.** Con millones de datos se puede comprobar hasta una diferencia muy pequeña. Que sea verdad no quiere decir que valga la pena. Si el equipo cree que el límite de Finanzas está mal, lo discute antes del próximo experimento, no después de ver el resultado.

</details>

**6.** Mides un modelo con 4000 pedidos de 40 clientes. Los pedidos de un mismo cliente se parecen mucho. Para saber cuánto puede variar el error usas bootstrap: sorteas 4000 pedidos muchas veces y calculas el error cada vez. ¿Qué está mal?

- A) Hay que sortear menos pedidos, porque 4000 son demasiados.
- B) Hay que sortear clientes completos, con todos sus pedidos.
- C) Hay que repetir el sorteo más veces, porque el rango sale muy pequeño.
- D) Nada, porque 4000 pedidos son suficientes.

<details><summary>Respuesta</summary>

**B.** Cien pedidos parecidos dicen casi lo mismo que unos pocos. Si sorteas pedidos sueltos, el rango sale demasiado pequeño y crees que estás más seguro de lo que estás. Repetir más veces calcula mejor el mismo rango equivocado.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
