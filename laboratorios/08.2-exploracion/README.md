# 08.2 Exploración y visualización de datos

> Objetivo: explorar un dataset para encontrar errores, atípicos y relaciones que cambian cómo se construye el modelo.

**Lectura previa:** ["Good Data Analysis"](https://developers.google.com/machine-learning/guides/good-data-analysis), Patrick Riley, Google. Lee "Technical" y "Process".

**Referencia:** [What is EDA? (NIST, Engineering Statistics Handbook)](https://www.itl.nist.gov/div898/handbook/eda/section1/eda11.htm).

## Contexto

Explorar es responder preguntas antes de entrenar: qué valores son posibles, cuáles faltan, qué se parece a qué y qué se relaciona con lo que quieres predecir.

### Atípicos

| Regla | Marca | Cuidado |
|---|---|---|
| IQR | Lo que pasa de Q3 + 1.5 × IQR, o queda bajo Q1 − 1.5 × IQR | En datos asimétricos marca muchos valores normales |
| z-score | Lo que está a más de 3 desviaciones de la media | Los mismos atípicos mueven la media y la desviación |

Las reglas marcan. La decisión es otra. Un valor imposible se corrige o se quita. Uno poco común se queda, y conviene saber qué lo produce.

### Correlación

| | Qué mide | Cuándo usarla |
|---|---|---|
| Pearson | Relación en línea recta | Sin atípicos fuertes |
| Spearman | Si una sube cuando la otra sube | Relaciones curvas, atípicos, variables por orden |

Una correlación cercana a 0 no dice que no haya relación. Puede subir hasta un punto y después bajar. Por eso se mira también la tabla por tramos.

### Clustering

Es aprendizaje no supervisado: agrupa filas parecidas sin una etiqueta. En exploración sirve para encontrar segmentos y preguntarse qué los distingue. Hay que escalar antes, porque se basa en distancias, y elegir cuántos grupos formar. La inercia baja siempre que agregas uno. Se busca el punto donde deja de bajar rápido.

### Hallazgo

Un hallazgo tiene una cifra y una consecuencia: "302 viajes cuestan exactamente 70 dólares porque el aeropuerto tiene tarifa fija, así que el modelo necesita una columna que lo marque". "La tarifa tiene atípicos" no cambia nada.

## Ejercicio 1: viajes en taxi

**Notebook:** [`ejercicio1_viajes.ipynb`](./starter/ejercicio1_viajes.ipynb).

1. Mira la distribución de la tarifa sin los valores que aplastan el gráfico (`TODO 1`).
2. Compara los atípicos que marcan el IQR y el z-score (`TODO 2`).
3. Separa los errores de la tarifa fija del aeropuerto (`TODO 3`).
4. Revisa qué significan los ceros en pasajeros y en propina.
5. Compara Pearson y Spearman (`TODO 4`) y mira la tarifa por tramos de distancia (`TODO 5`).
6. Forma grupos de viajes y descríbelos (`TODO 6`).

## Ejercicio 2: distribución, ceros y atípicos

**Notebook:** [`ejercicio2_duracion.ipynb`](./starter/ejercicio2_duracion.ipynb), con la duración de los viajes.

1. Dibuja la distribución y mide su asimetría.
2. Cuenta los valores imposibles.
3. Cuenta los atípicos con las dos reglas.
4. Busca qué los explica.
5. Trata los 0 pasajeros como faltantes.

## Ejercicio 3: relación con el target

**Notebook:** [`ejercicio3_pagos.ipynb`](./starter/ejercicio3_pagos.ipynb), con los pagos fraudulentos.

1. Calcula la tasa de fraude por método de pago.
2. Calcula la tasa por tramos de monto.
3. Compara las dos correlaciones de cada variable con el fraude.
4. Forma grupos de pagos y mira su tasa de fraude.
5. Escribe un hallazgo con cifras.

La última celda de los ejercicios 2 y 3 dice `OK` o `revisa` por cada paso.

## Preguntas

**1.** Un sensor registra 99 999 cuando falla. Hay 40 de esos valores entre 5000 lecturas de 10 a 30 grados. El z-score marca solo esos 40. ¿Qué haces antes de confiar en la regla para el resto?

- A) Bajar el límite de 3 a 2 desviaciones con los datos como están.
- B) Reemplazar los 40 por la media de todas las lecturas.
- C) Cambiar a Pearson, que no usa la media ni la desviación.
- D) Quitar esos 40 y calcular la media y la desviación otra vez.

<details><summary>Respuesta</summary>

**D.** Con esos valores la desviación es enorme y una lectura de 80 grados parece normal. Reemplazarlos por la media de todas también está mal: esa media ya incluye los 99 999.

</details>

**2.** El IQR marca como atípicas el 9% de las compras. Al revisarlas, casi todas son de clientes mayoristas. ¿Qué haces?

- A) Conservarlas y agregar una columna con el tipo de cliente.
- B) Quitarlas, porque una regla estadística las marcó.
- C) Quitar la mitad, para reducir su efecto en el modelo.
- D) Reemplazar su monto por el límite superior del IQR.

<details><summary>Respuesta</summary>

**A.** Son compras reales de un grupo distinto. Quitarlas deja al modelo sin saber nada de los clientes que más compran.

</details>

**3.** La correlación de Pearson entre edad y gasto médico es 0.05. La tabla por tramos muestra gasto alto en niños y en mayores de 65. ¿Qué concluyes?

- A) Que la edad no aporta información y se puede quitar.
- B) Que la tabla está mal, porque la correlación es casi 0.
- C) Que hay una relación con forma de U que Pearson no detecta.
- D) Que hace falta escalar la edad y calcularla otra vez.

<details><summary>Respuesta</summary>

**C.** Pearson busca una recta. Spearman tampoco la vería, porque el gasto baja y después sube. La tabla por tramos sí.

</details>

**4.** Se agrupan clientes con KMeans usando ingreso anual (de 5000 a 90 000) y número de hijos (de 0 a 5), sin escalar. ¿Qué pasa?

- A) Los grupos dependen casi solo del número de hijos.
- B) KMeans escala las columnas por su cuenta antes de agrupar.
- C) KMeans no puede trabajar con dos columnas de distinto tipo.
- D) Los grupos dependen casi solo del ingreso.

<details><summary>Respuesta</summary>

**D.** La distancia entre dos clientes es casi igual a su diferencia de ingreso. Con las columnas escaladas, las dos pesan.

</details>

**5.** La inercia de KMeans es 900 con 2 grupos, 400 con 3, 370 con 4 y 350 con 5. ¿Cuántos grupos pruebas primero?

- A) 5, porque tiene la inercia más baja de todas.
- B) 3, porque después la inercia casi no baja.
- C) 2, porque con menos grupos cada uno es más grande.
- D) 4, porque está en la mitad de las opciones probadas.

<details><summary>Respuesta</summary>

**B.** La inercia siempre baja al agregar grupos. El punto útil es donde agregar otro ya no cambia mucho. Después se mira si esos grupos significan algo.

</details>

**6.** ¿Cuál es un hallazgo que cambia el modelo?

- A) La columna `monto` tiene una distribución asimétrica y varios atípicos.
- B) La matriz de correlación muestra relaciones de distinta intensidad.
- C) El 12% de los clientes nuevos cancela, contra el 3% del resto: conviene una columna de antigüedad.
- D) El dataset tiene 48 000 filas, 22 columnas y pocos valores faltantes.

<details><summary>Respuesta</summary>

**C.** Tiene una cifra, una comparación y una decisión. Los demás describen el dataset y no dicen qué hacer.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit. Hoy se asigna el [PSet 3](../../psets/pset-03/README.md), que vence en la 12.1.
