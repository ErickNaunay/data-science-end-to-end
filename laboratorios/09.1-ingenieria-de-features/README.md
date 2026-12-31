# 09.1 Ingeniería de características

> Objetivo: construir features que existan en el momento de predecir y codificar cada variable según el modelo que la va a usar.

**Lectura previa:** ["Rules of Machine Learning: Best Practices for ML Engineering"](https://developers.google.com/machine-learning/guides/rules-of-ml), Martin Zinkevich, Google. Lee las reglas 16 a 22.

**Referencia:** Designing Machine Learning Systems, Chip Huyen (2022), Cap. 5: Feature Engineering.

## Contexto

### Disponibilidad

Una feature es una columna que recibe el modelo. Antes de crear una, pregunta si vas a tener ese dato en el momento de predecir. En el historial están la duración del viaje, la fecha del reclamo o el estado final del pedido, pero cuando el modelo tiene que responder todavía no han pasado. Si los usas, el modelo se ve perfecto en el notebook y falla en producción.

### Tipos de feature

| Tipo | Ejemplo | Por qué ayuda |
|---|---|---|
| Parte de una fecha | Fin de semana, hora pico | El modelo no puede leer una fecha |
| Ciclo | Seno y coseno de la hora | Las 23 y las 0 quedan cerca |
| Razón | Monto dividido para los kilómetros | Compara casos de distinto tamaño |
| Regla de negocio | Tarifa fija del aeropuerto | Le dice al modelo algo que tú ya sabes |

### Cómo pasar una categoría a números

| Codificación | Modelo lineal o red neuronal | Árboles |
|---|---|---|
| One-hot | Sí | Sí, con pocas categorías |
| Ordinal | Solo si el orden existe (bajo, medio, alto) | Sí |
| Promedio del target | Sí, calculado sin fuga | Sí, calculado sin fuga |

One-hot crea una columna de 0 y 1 por cada categoría. Ordinal le pone un número a cada una. El promedio del target cambia cada categoría por el promedio de lo que quieres predecir: por ejemplo, cambia cada barrio por el precio promedio de sus casas.

Si hay cientos de categorías, one-hot crea cientos de columnas casi vacías, y el promedio del target usa una sola. Ese promedio se calcula solo con los datos de entrenamiento, y sin contar la fila que estás cambiando. `TargetEncoder` de scikit-learn lo hace por ti dentro de un `Pipeline`.

Si tus datos tienen fecha, el promedio de cada fila usa solo las filas anteriores, porque ese día no conocías las demás. En los datos de prueba usas el promedio de todo el entrenamiento, y una categoría nueva recibe el promedio general.

Con pocas filas, el promedio de una categoría es poco confiable. Se mezcla con el general:

```
valor = (n × promedio de la categoría + m × promedio general) / (n + m)
```

`n` es cuántas filas tiene la categoría. `m` lo eliges tú: mientras más alto, más pesa el promedio general.

### Interacciones

Una interacción es cuando el efecto de una columna depende de otra. Por ejemplo, cada kilómetro cuesta más en hora pico. Un modelo lineal suma el efecto de cada columna por separado y no lo puede ver. Para que lo aprenda, le agregas una columna que es `distancia × hora_pico`. Un árbol lo puede encontrar por su cuenta.

### Importancia por permutación

Sirve para saber qué columnas usa el modelo. Desordenas los valores de una y mides cuánto sube el error. Si no sube, el modelo no la necesita. Eso no significa que el dato no importe: puede ser que otra columna diga lo mismo.

## Ejercicio 1: features para estimar la tarifa

**Notebook:** [`ejercicio1_tarifa.ipynb`](./starter/ejercicio1_tarifa.ipynb).

1. Marca qué columnas se conocen al pedir el taxi (`TODO 1`).
2. Convierte la hora en un ciclo (`TODO 2`).
3. Crea la columna de tarifa fija y una razón para explorar (`TODO 3`).
4. Compara one-hot y ordinal en un modelo lineal y en un árbol (`TODO 4`).
5. Codifica una columna con más de mil categorías, con fuga y sin fuga (`TODO 5`).

## Ejercicio 2: features disponibles al cobrar

**Notebook:** [`ejercicio2_pagos.ipynb`](./starter/ejercicio2_pagos.ipynb), con los pagos de la app.

1. Marca qué columnas se conocen al cobrar.
2. Crea la feature de madrugada.
3. Convierte la hora en un ciclo.
4. Crea el monto por kilómetro.
5. Mide la tasa de fraude en cada caso.

## Ejercicio 3: codificación según el modelo

**Notebook:** [`ejercicio3_codificacion.ipynb`](./starter/ejercicio3_codificacion.ipynb), con la zona de destino de los viajes.

1. Escribe la función que mide una codificación con un modelo.
2. Compara cuatro combinaciones.
3. Di qué codificación no sirve para el modelo lineal.
4. Cuenta las columnas que crearía one-hot en una variable con muchas categorías.
5. Usa el promedio del target con fuga y sin fuga.

La última celda de los ejercicios 2 y 3 dice `OK` o `revisa` por cada paso.

## Preguntas

**1.** Un hospital quiere predecir, cuando un paciente llega a emergencias, si se va a quedar internado. El historial tiene cuatro columnas. ¿Cuál no puede usar el modelo?

- A) La edad que la recepción anota cuando el paciente llega.
- B) La hora y el día de la semana en que llegó.
- C) El número de noches que el paciente pasó en el hospital.
- D) El número de veces que vino a emergencias el año anterior.

<details><summary>Respuesta</summary>

**C.** Las noches se conocen cuando el paciente se va. Además contienen la respuesta: quien no se quedó internado tiene 0. Las otras tres columnas existen en el momento de predecir.

</details>

**2.** Una regresión logística estima si un cliente va a pagar su préstamo. Una columna dice en qué banco tiene su cuenta. Hay 30 bancos, y alguien los numera del 1 al 30 en orden alfabético. ¿Qué problema tiene?

- A) El modelo aprende un efecto distinto para cada banco, y 30 efectos son demasiados.
- B) El modelo solo acepta columnas con valores de 0 y 1, y va a dar un error.
- C) El modelo va a poner en el mismo grupo a los bancos con un riesgo parecido.
- D) El modelo suma lo mismo cada vez que el número sube uno, y los bancos no tienen orden.

<details><summary>Respuesta</summary>

**D.** Para el modelo, el banco 30 está 29 pasos más lejos que el banco 1, y cada paso cambia el resultado en la misma cantidad. En una logística, lo que sube o baja siempre igual es el logit, que vas a ver en la clase 10.2. Con one-hot, cada banco tiene su propia columna y su propio efecto.

</details>

**3.** Un modelo estima cuánto demora un pedido. Lo entrenas con los pedidos de enero a octubre y lo pruebas con los de noviembre. Una columna es el restaurante, y cambias cada uno por su demora promedio. ¿Con qué pedidos calculas ese promedio para una fila de junio?

- A) Con todos los pedidos de ese restaurante, de enero a noviembre.
- B) Con los pedidos de ese restaurante de enero a octubre, contando esa misma fila.
- C) Con los pedidos de ese restaurante anteriores a esa fila.
- D) Con los pedidos de ese restaurante de junio, contando esa misma fila.

<details><summary>Respuesta</summary>

**C.** El día del pedido solo conocías lo que ya había pasado. Si el promedio incluye la misma fila o pedidos posteriores, el modelo recibe parte de la respuesta y el error sale más bajo que el real. Para noviembre usas el promedio de enero a octubre. Un restaurante nuevo recibe el promedio de todos.

</details>

**4.** Un modelo lineal estima las ventas de helados y recibe el mes como un número del 1 al 12. Para el modelo, diciembre (12) y enero (1) son los meses más alejados, pero en la vida real son vecinos. ¿Cómo lo corriges?

- A) Dividiendo el mes para 12, para que todos los valores estén entre 0 y 1.
- B) Cambiando el mes por una sola columna, su seno.
- C) Usando el logaritmo del mes, que acerca los números grandes.
- D) Cambiando el mes por dos columnas, su seno y su coseno.

<details><summary>Respuesta</summary>

**D.** El seno y el coseno juntos ponen los meses en un círculo, como en un reloj, y ahí enero sigue a diciembre. Con el seno solo, enero y mayo tienen el mismo valor, 0.5. Si divides para 12, diciembre es 1 y enero es 0.08: siguen lejos.

</details>

**5.** Un modelo estima si un cliente va a devolver lo que compró. Crees que devuelven menos los que consiguieron un buen descuento. Un cliente pagó 8 dólares por algo que cuesta 10. Otro pagó 80 por algo que cuesta 100. Los dos tuvieron el mismo descuento. ¿Qué columna les da el mismo valor?

- A) El precio que pagó dividido para el precio normal.
- B) El precio normal menos el precio que pagó.
- C) El precio que pagó menos el precio promedio de la tienda.
- D) El precio que pagó, en logaritmo.

<details><summary>Respuesta</summary>

**A.** 8 / 10 y 80 / 100 dan 0.8. Con la resta salen 2 y 20 dólares, y parece que el segundo tuvo un descuento diez veces mejor. Una razón sirve para comparar casos de distinto tamaño. Antes de dividir, revisa que el precio normal no sea 0.

</details>

**6.** Un modelo estima el tiempo de entrega. Tiene las columnas `clima` (sol o lluvia) y `lluvia_mm` (cuántos milímetros llovió). Desordenas los valores de `clima` y el error casi no sube. ¿Qué significa?

- A) Que `clima` tiene la respuesta y por eso el modelo la ignora.
- B) Que este modelo no necesita `clima`, porque `lluvia_mm` ya le dice casi lo mismo.
- C) Que hay un error en el cálculo, porque el clima siempre afecta una entrega.
- D) Que el clima no afecta el tiempo de entrega y no vale la pena medirlo.

<details><summary>Respuesta</summary>

**B.** Desordenar una columna y ver cuánto sube el error se llama importancia por permutación. Mide cuánto usa este modelo la columna, no si el clima importa en la calle. Si quitas las dos columnas a la vez, el error puede subir mucho.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
