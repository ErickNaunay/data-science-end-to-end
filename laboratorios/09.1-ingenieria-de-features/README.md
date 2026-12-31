# 09.1 Ingeniería de características

> Objetivo: construir features que existan en el momento de predecir y codificar cada variable según el modelo que la va a usar.

**Lectura previa:** ["Rules of Machine Learning: Best Practices for ML Engineering"](https://developers.google.com/machine-learning/guides/rules-of-ml), Martin Zinkevich, Google. Lee las reglas 16 a 22.

**Referencia:** Designing Machine Learning Systems, Chip Huyen (2022), Cap. 5: Feature Engineering.

## Contexto

### Disponibilidad

Antes de crear una feature, pregunta si ese dato existe cuando el modelo responde. La duración de un viaje, la fecha de un reclamo o el estado final de un pedido están en el historial y no existen en ese momento. Un modelo que los usa se ve perfecto en el notebook y falla en producción.

### Tipos de feature

| Tipo | Ejemplo | Por qué ayuda |
|---|---|---|
| Parte de una fecha | Fin de semana, hora pico | El modelo no puede leer una fecha |
| Ciclo | Seno y coseno de la hora | Las 23 y las 0 quedan cerca |
| Razón | Monto por kilómetro | Compara casos de distinto tamaño |
| Regla de negocio | Tarifa fija del aeropuerto | Le dice al modelo algo que tú ya sabes |

### Codificación

| Codificación | Modelo lineal o red neuronal | Árboles |
|---|---|---|
| One-hot | Sí | Sí, con pocas categorías |
| Ordinal | Solo si el orden existe (bajo, medio, alto) | Sí |
| Promedio del target | Sí, calculado sin fuga | Sí, calculado sin fuga |

Con cientos de categorías, one-hot crea cientos de columnas casi vacías. El promedio del target usa una sola. Se calcula con los datos de entrenamiento y nunca con la fila que se está codificando. `TargetEncoder` de scikit-learn lo hace dentro de un `Pipeline`.

### Interacciones

Un modelo lineal suma el efecto de cada columna por separado. Si el efecto de una depende de otra, como la distancia en hora pico, hay que darle una columna con la multiplicación de las dos. Un árbol puede encontrarla por su cuenta.

### Importancia por permutación

Desordenas los valores de una columna y mides cuánto sube el error. Si no sube, el modelo no la necesita. Eso no dice que la columna no importe: puede que otra repita la misma información.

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

- A) El número de noches que el paciente pasó en el hospital.
- B) El número de veces que vino a emergencias el año anterior.
- C) La hora y el día de la semana en que llegó.
- D) La edad que la recepción anota cuando el paciente llega.

<details><summary>Respuesta</summary>

**A.** Las noches se conocen cuando el paciente se va. Además contienen la respuesta: quien no se quedó internado tiene 0. Las otras tres columnas existen en el momento de predecir.

</details>

**2.** Un modelo de regresión lineal estima el precio de un auto. La columna `color` tiene rojo, verde y azul, y alguien la reemplaza por 0, 1 y 2. ¿Qué queda obligado a suponer el modelo?

- A) Que cada color tiene su propio efecto en el precio, sin relación con los otros dos.
- B) Que el rojo no tiene precio, porque su código es 0.
- C) Que los tres colores tienen el mismo efecto en el precio del auto.
- D) Que pasar de rojo a azul cambia el precio el doble que pasar de rojo a verde.

<details><summary>Respuesta</summary>

**D.** El modelo aprende un solo coeficiente y lo multiplica por 0, 1 o 2. Los colores no tienen orden y el código les da uno. Con una columna por color, cada uno tiene su propio coeficiente.

</details>

**3.** Un modelo estima el precio de una casa. Una de sus columnas es el barrio: hay 900 y muchos tienen solo 2 o 3 casas vendidas. Alguien reemplaza cada barrio por el precio promedio de sus casas. Calcula ese promedio con todos los datos y después separa entrenamiento y validación. ¿Qué pasa con el error?

- A) Sale igual en validación y en producción.
- B) Sale más bajo en validación que en producción.
- C) Sale más alto en validación que en producción.
- D) No se puede medir, porque 900 barrios son demasiados.

<details><summary>Respuesta</summary>

**B.** Si un barrio tiene dos casas, la mitad del promedio es el precio de la casa que el modelo tiene que estimar. En producción llega una casa nueva, su precio no está en el promedio y el error sube. Se corrige calculando el promedio solo con los datos de entrenamiento.

</details>

**4.** Un modelo lineal estima las ventas de helados y usa el mes como un número del 1 al 12. Diciembre y enero tienen ventas parecidas, pero el modelo los trata como los más alejados. ¿Qué transformación corrige el problema?

- A) Reemplazar el mes solo por su seno, que sube y baja a lo largo del año como las ventas.
- B) Aplicar logaritmo al mes, que acerca los valores altos entre sí y reduce la distancia.
- C) Reemplazar el mes por su seno y su coseno, que lo ubican en un círculo.
- D) Escalar el mes entre 0 y 1, para que la distancia entre diciembre y enero sea menor que 11.

<details><summary>Respuesta</summary>

**C.** Al escalar, diciembre queda en 1 y enero en 0: siguen en los extremos. Con el seno solo, enero y mayo reciben el mismo valor, 0.5, aunque no se parecen. Hacen falta los dos.

</details>

**5.** Un modelo estima el tiempo de entrega de una moto. El equipo sabe que la lluvia casi no retrasa los viajes cortos y retrasa mucho los largos. El modelo es lineal y ya tiene las columnas `distancia` y `llueve` (0 o 1). ¿Qué agregas?

- A) Una columna con el logaritmo de `distancia`, para que los viajes largos pesen menos.
- B) Una columna con `distancia` multiplicada por `llueve`, para que un efecto dependa del otro.
- C) Una columna con `distancia` sumada a `llueve`, para que el modelo reciba las dos en un solo dato.
- D) Nada: con las dos columnas, el modelo ya aprende que la lluvia afecta más a los viajes largos.

<details><summary>Respuesta</summary>

**B.** Un modelo lineal suma el efecto de cada columna por separado: la lluvia agregaría los mismos minutos a todos los viajes. La multiplicación, llamada interacción, permite que el efecto de una columna dependa de la otra.

</details>

**6.** Un gradient boosting estima el tiempo de entrega. Quitas la columna `clima` y el error de validación casi no cambia. La importancia por permutación de `clima` también es cercana a 0. El modelo tiene además `lluvia_mm`. ¿Qué concluyes?

- A) Que el clima no influye en el tiempo de entrega, y no vale la pena medirlo.
- B) Que hay un error en el cálculo, porque el clima siempre influye en una entrega.
- C) Que `clima` repite lo que dicen otras columnas, y este modelo no lo necesita.
- D) Que `clima` contiene la respuesta, y por eso el modelo la ignora.

<details><summary>Respuesta</summary>

**C.** La importancia mide cuánto usa este modelo una columna, no si el clima importa en la calle. Los milímetros de lluvia ya dan casi la misma información. Si quitas las dos, el error puede subir.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
