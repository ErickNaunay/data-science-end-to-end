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

### Media y mediana

La media suma todos los valores y unos pocos muy altos la mueven mucho. La mediana es el valor del medio y casi no se mueve. Si la media es mucho mayor que la mediana, la distribución tiene una cola a la derecha: pasa con ingresos, precios y tiempos de espera.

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

**1.** Un sensor de temperatura registra 99 999 cuando falla. En un archivo de 5000 lecturas hay 40 de esos valores, y el resto está entre 10 y 30 grados. Marcas como atípico todo lo que está a más de 3 desviaciones de la media, y la regla encuentra solo esos 40. ¿Puedes confiar en ella para detectar una lectura de 80 grados?

- A) No: esos 40 valores inflan la desviación. Hay que quitarlos y calcularla otra vez.
- B) Sí: 80 grados está muy lejos de 30, así que cualquier regla lo va a marcar.
- C) No: hay que reemplazar los 40 valores por la media actual y volver a aplicar la regla.
- D) Sí: la regla encontró las 40 fallas sin marcar ninguna lectura correcta por error.

<details><summary>Respuesta</summary>

**A.** Con los 99 999, la desviación es de casi 9000 y una lectura de 80 grados parece normal. Reemplazarlos por la media actual tampoco sirve, porque esa media ya incluye las fallas: es de unos 800 grados.

</details>

**2.** La regla del IQR marca como atípicas el 9% de las compras de una distribuidora. Al revisarlas, encuentras que casi todas son de clientes mayoristas. ¿Qué haces antes de entrenar un modelo que estima el monto?

- A) Las quito, porque una regla estadística conocida las marcó y podrían dañar el modelo.
- B) Las reemplazo por el límite superior del IQR, para conservar la fila sin el valor extremo.
- C) Las conservo sin cambios, porque un 9% de atípicos no afecta a ningún modelo.
- D) Las conservo y agrego una columna con el tipo de cliente, porque son compras reales.

<details><summary>Respuesta</summary>

**D.** La regla señala valores raros para revisarlos, no para borrarlos. Sin esas filas, el modelo no aprende nada de los clientes que más compran. Con la columna, puede aprender que son un grupo distinto.

</details>

**3.** La correlación de Pearson entre la edad y el gasto médico es de 0.05. Al agrupar por edad, el gasto es alto en menores de 5 años, bajo entre 20 y 40 y alto después de 65. ¿Qué concluyes?

- A) Que la edad causa el gasto en los extremos, porque el patrón aparece en los dos.
- B) Que hay que usar Spearman, porque detecta cualquier relación que no sea una recta.
- C) Que la edad está relacionada con el gasto, con una forma de U que Pearson no puede ver.
- D) Que la edad casi no aporta y se puede quitar, porque la correlación está muy cerca de 0.

<details><summary>Respuesta</summary>

**C.** Pearson mide qué tan cerca están los datos de una recta. Spearman mide si una variable sube o baja siempre con la otra, y aquí el gasto baja y después sube. La tabla por grupos muestra la relación, pero no demuestra la causa.

</details>

**4.** Una empresa publica que el salario promedio de sus 100 empleados es de 2400 dólares. La mediana es de 900. ¿Qué te dice esa diferencia?

- A) Que hay un error de cálculo, porque con 100 personas las dos medidas deben salir parecidas.
- B) Que la mayoría gana cerca de 2400 y unos pocos salarios bajos reducen la mediana.
- C) Que los salarios están repartidos de forma simétrica entre 900 y 2400 dólares.
- D) Que unos pocos salarios muy altos suben el promedio, y la mitad gana 900 o menos.

<details><summary>Respuesta</summary>

**D.** La mediana es el valor del medio y no se mueve por unos pocos salarios enormes. El promedio sí. Si quieres saber cuánto gana una persona típica de la empresa, la mediana responde mejor.

</details>

**5.** Quieres agrupar clientes con KMeans usando dos columnas: el ingreso anual, de 5000 a 90 000 dólares, y el número de hijos, de 0 a 5. No escalas los datos. ¿Cómo van a quedar los grupos?

- A) Separados casi solo por el ingreso, porque una diferencia de miles pesa más que una de 5.
- B) Separados al azar, porque KMeans no puede combinar dólares con número de hijos.
- C) Separados por las dos por igual, porque KMeans compara la distancia dentro de cada columna.
- D) Separados casi solo por el número de hijos, porque tiene pocos valores y es más fácil de dividir.

<details><summary>Respuesta</summary>

**A.** KMeans mide la distancia entre clientes con los números que recibe. Dos hijos más suman 2 a la diferencia y un ingreso distinto suma miles. Al escalar, las dos columnas quedan en un rango parecido.

</details>

**6.** Tres analistas presentan un hallazgo del mismo dataset de clientes. ¿Cuál ayuda a decidir algo sobre el modelo?

- A) "El dataset tiene 48 000 filas y 22 columnas. Falta el 4% de los códigos postales y no hay repetidos".
- B) "El 12% de los clientes con menos de 3 meses cancela, contra el 3% del resto. Conviene una columna de antigüedad".
- C) "La matriz de correlación muestra relaciones de distinta intensidad. La más alta es de 0.71, entre peso y volumen".
- D) "El monto de compra es asimétrico y tiene atípicos. La media es de 85 dólares y la mediana, de 40".

<details><summary>Respuesta</summary>

**B.** Compara dos grupos con cifras y termina en una decisión. Los otros tres son correctos y describen los datos, pero no dicen qué cambiar en el modelo.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit. Hoy se asigna el [PSet 3](../../psets/pset-03/README.md), que vence en la 12.1.
