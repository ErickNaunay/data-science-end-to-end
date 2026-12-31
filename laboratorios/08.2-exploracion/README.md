# 08.2 Exploración y visualización de datos

> Objetivo: explorar un dataset para encontrar errores, atípicos y relaciones que cambian cómo se construye el modelo.

**Lectura previa:** ["Good Data Analysis"](https://developers.google.com/machine-learning/guides/good-data-analysis), Patrick Riley, Google. Lee "Technical" y "Process".

**Referencia:** [What is EDA? (NIST, Engineering Statistics Handbook)](https://www.itl.nist.gov/div898/handbook/eda/section1/eda11.htm).

## Contexto

Explorar es revisar los datos antes de entrenar. Quieres saber qué valores son posibles, cuáles faltan y qué columnas tienen relación con lo que vas a predecir.

### Atípicos

| Regla | Marca | Cuidado |
|---|---|---|
| IQR | Lo que está sobre Q3 + 1.5 × IQR o debajo de Q1 − 1.5 × IQR. El IQR es la distancia entre Q1 y Q3, donde está la mitad central de los datos | Si los datos tienen una cola larga, marca muchos valores normales |
| z-score | Lo que está a más de 3 desviaciones de la media | Los mismos atípicos mueven la media y la desviación |

Estas reglas dicen qué valores revisar, no cuáles borrar. Si el valor es imposible, corrígelo o quítalo. Si es raro pero posible, déjalo y averigua por qué pasa.

### Correlación

| | Qué mide | Cuándo usarla |
|---|---|---|
| Pearson | Relación en línea recta | Sin atípicos fuertes |
| Spearman | Si una sube cuando la otra sube | Relaciones curvas, atípicos, variables por orden |

Una correlación cercana a 0 no significa que no haya relación. Puede que una variable suba hasta un punto y después baje, y eso no lo ven ni Pearson ni Spearman. Por eso conviene agrupar por rangos y mirar el promedio de cada uno.

### Clustering

Agrupa las filas que se parecen, sin que le digas cuáles son los grupos. Sirve para descubrir tipos de clientes o de viajes y ver en qué se diferencian. Antes hay que escalar las columnas, es decir, llevarlas al mismo rango, porque el método mide distancias. También tienes que decidir cuántos grupos quieres. La inercia mide qué tan separadas están las filas de cada grupo: siempre baja si agregas grupos, así que busca el punto donde deja de bajar rápido.

### Hallazgo

Un hallazgo tiene una cifra y dice qué hacer con ella: "302 viajes cuestan exactamente 70 dólares porque el aeropuerto tiene tarifa fija, así que el modelo necesita una columna que lo marque". Con "La tarifa tiene atípicos" no sabes qué hacer.

### Fórmulas

| Medida | Cómo se calcula |
|---|---|
| Media | suma de los valores / cuántos hay |
| Desviación estándar | raíz( Σ (valor − media)² / (n − 1) ) |
| Z-score | (valor − media) / desviación estándar |
| IQR | Q3 − Q1. Entre Q1 y Q3 está la mitad central de los datos |
| Límites con IQR | Q1 − 1.5 × IQR y Q3 + 1.5 × IQR |
| Correlación de Pearson | Σ (x − media de x)(y − media de y) / ( (n − 1) × desviación de x × desviación de y ) |

### Media y mediana

Si en un grupo una persona gana mucho más que las demás, la media sube y la mediana casi no cambia, porque la mediana es el valor del medio. Cuando la media es mucho mayor que la mediana, hay unos pocos valores muy altos. Pasa con los ingresos, los precios y los tiempos de espera.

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

**1.** Un sensor de temperatura escribe 99 999 cuando falla. En un archivo de 5000 lecturas hay 40 de esos valores, y el resto está entre 10 y 30 grados. Marcas como raro todo lo que está a más de 3 desviaciones de la media. Con esos datos, ¿tu regla marcaría una lectura de 80 grados?

- A) Sí, porque la regla ya encontró los 40 errores sin equivocarse.
- B) No, porque la regla solo sirve si los errores son más de 100.
- C) Sí, porque 80 está muy lejos de los 30 grados que son lo máximo normal.
- D) No, porque los 99 999 agrandan tanto la desviación que 80 parece normal.

<details><summary>Respuesta</summary>

**D.** Con los 99 999 incluidos, la media es de unos 800 grados y la desviación es de casi 9000. Hay que quitar primero esos 40 valores, calcular otra vez la media y la desviación, y recién ahí aplicar la regla.

</details>

**2.** Una distribuidora revisa sus compras con la regla del IQR, que marca los valores muy alejados de la mitad central de los datos. La regla marca el 9% de las compras. Al revisarlas, casi todas son de clientes mayoristas. ¿Qué haces antes de entrenar un modelo que estima el monto?

- A) Las cambio por el valor máximo que acepta la regla.
- B) Las dejo, y agrego una columna que dice qué tipo de cliente es.
- C) Las dejo como están, porque el 9% no afecta a ningún modelo.
- D) Las quito, porque la regla dice que son valores raros.

<details><summary>Respuesta</summary>

**B.** La regla dice qué valores revisar, no cuáles borrar. Son compras de verdad. Si las quitas, el modelo no aprende nada de los clientes que más compran. Con la columna, puede aprender que son un grupo distinto.

</details>

**3.** La correlación de Pearson entre la edad y el gasto médico es de 0.05, casi cero. Pero cuando agrupas por edad, ves que gastan mucho los niños menores de 5 años, poco los adultos de 20 a 40 y mucho los mayores de 65. ¿La edad sirve para estimar el gasto?

- A) No, porque el gasto sube y baja, y un modelo no puede aprender eso.
- B) Sí, y Spearman lo mostraría, porque ve cualquier tipo de relación.
- C) Sí. Hay una relación, pero tiene forma de U y Pearson solo ve líneas rectas.
- D) No, porque una correlación de casi cero dice que no hay relación.

<details><summary>Respuesta</summary>

**C.** Pearson mide qué tan cerca están los datos de una recta. Spearman mide si una variable siempre sube, o siempre baja, cuando la otra sube. Aquí el gasto baja y después sube, así que ninguna de las dos lo ve. La tabla por grupos sí.

</details>

**4.** Una empresa publica que el salario promedio de sus 100 empleados es de 2400 dólares. La mediana es de 900. ¿Qué te dice esa diferencia?

- A) Que unos pocos salarios muy altos suben el promedio, y la mitad gana 900 o menos.
- B) Que hay un error de cálculo, porque con 100 personas las dos medidas deben salir parecidas.
- C) Que la mayoría gana cerca de 2400 y unos pocos salarios bajos reducen la mediana.
- D) Que los salarios están repartidos de forma simétrica entre 900 y 2400 dólares.

<details><summary>Respuesta</summary>

**A.** La mediana es el valor del medio y no se mueve por unos pocos salarios enormes. El promedio sí. Si quieres saber cuánto gana una persona típica de la empresa, la mediana responde mejor.

</details>

**5.** Quieres agrupar clientes con KMeans usando dos columnas: el ingreso anual, de 5000 a 90 000 dólares, y el número de hijos, de 0 a 5. No escalas las columnas, es decir, no las llevas al mismo rango. ¿Cómo van a quedar los grupos?

- A) Separados casi solo por el número de hijos, porque tiene pocos valores y es más fácil de dividir.
- B) Separados casi solo por el ingreso, porque una diferencia de miles pesa más que una de 5.
- C) Separados al azar, porque KMeans no puede combinar dólares con número de hijos.
- D) Separados por las dos por igual, porque KMeans compara la distancia dentro de cada columna.

<details><summary>Respuesta</summary>

**B.** KMeans mide la distancia entre clientes con los números que recibe. Dos hijos más suman 2 a la diferencia y un ingreso distinto suma miles. Al escalar, las dos columnas quedan en un rango parecido.

</details>

**6.** Cuatro analistas revisan los mismos datos de clientes y cada uno cuenta lo que encontró. ¿Cuál de estas frases te dice qué cambiar en el modelo?

- A) "El monto de compra tiene valores muy altos y mucha diferencia entre clientes. La media es de 85 dólares y la mediana, de 40".
- B) "Hay 48 000 filas y 22 columnas. Falta el 4% de los códigos postales y no hay repetidos".
- C) "El 12% de los clientes con menos de 3 meses cancela, contra el 3% del resto. Falta una columna de antigüedad".
- D) "La correlación más alta es de 0.71, entre el peso y el volumen de los paquetes".

<details><summary>Respuesta</summary>

**C.** Compara dos grupos con cifras y termina en algo que hacer. Las otras tres frases son correctas, pero solo describen los datos.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit. Hoy se asigna el [PSet 3](../../psets/pset-03/README.md), que vence en la 12.1.
