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

**1.** Un modelo predice, cuando un paciente llega a emergencias, si va a quedar internado. ¿Qué columna no puede usar?

- A) El número de noches que pasó en el hospital.
- B) La edad que registró la recepción al llegar.
- C) El número de visitas que hizo el año anterior.
- D) La hora y el día de la semana en que llegó.

<details><summary>Respuesta</summary>

**A.** Las noches se conocen al salir. Además contienen la respuesta: quien no quedó internado tiene 0.

</details>

**2.** La columna `color` tiene rojo, verde y azul. Alguien la codifica como 0, 1 y 2 y entrena una regresión lineal. ¿Qué asume el modelo?

- A) Que los tres colores aportan lo mismo al resultado.
- B) Que cada color tiene su propio coeficiente.
- C) Que azul está al doble de distancia de rojo que verde.
- D) Que rojo no aporta porque su código es 0.

<details><summary>Respuesta</summary>

**C.** El modelo aprende un solo coeficiente y lo multiplica por 0, 1 y 2. Un orden que no existe se vuelve parte de la predicción.

</details>

**3.** Una columna de barrio tiene 900 valores, muchos con 2 o 3 filas. Se reemplaza por el precio promedio del barrio, calculado con todo el dataset. ¿Qué pasa?

- A) El modelo no aprende, porque 900 promedios son demasiados.
- B) El error de validación sale más alto que el de producción.
- C) Nada, porque el promedio del barrio es un dato público.
- D) El error de validación sale más bajo que el de producción.

<details><summary>Respuesta</summary>

**D.** En un barrio con dos ventas, el promedio contiene la mitad de la respuesta. En producción llega una venta nueva y esa ayuda desaparece.

</details>

**4.** El mes va de 1 a 12. ¿Por qué usar seno y coseno en un modelo lineal?

- A) Porque el modelo lineal no acepta números mayores que 10.
- B) Porque diciembre y enero son vecinos y como números están a 11.
- C) Porque así el mes ocupa una sola columna en lugar de doce.
- D) Porque el seno y el coseno eliminan la estacionalidad.

<details><summary>Respuesta</summary>

**B.** Los dos valores juntos ubican cada mes en un círculo. Con uno solo, dos meses distintos quedarían en el mismo punto.

</details>

**5.** Un equipo quiere que su modelo sepa que los envíos a islas pagan un recargo fijo. ¿Qué es lo más directo?

- A) Esperar a que un modelo con más capas lo aprenda solo.
- B) Quitar los envíos a islas, porque son un caso distinto.
- C) Crear una columna que valga 1 cuando el destino es una isla.
- D) Escalar la distancia para que las islas queden más lejos.

<details><summary>Respuesta</summary>

**C.** Es una regla que ya conocen. Con la columna, hasta un modelo simple la aprende con pocos ejemplos.

</details>

**6.** Una variable tiene cuatro categorías y se va a usar en un gradient boosting. One-hot da un MAE de 3.21 y ordinal de 3.22. ¿Qué conviene?

- A) Cualquiera: el árbol corta el orden en partes y la diferencia es mínima.
- B) One-hot, porque la diferencia demuestra que es mejor.
- C) Ninguna, porque el gradient boosting no usa categorías.
- D) El promedio del target, porque siempre supera a las otras dos.

<details><summary>Respuesta</summary>

**A.** A un árbol el orden inventado le afecta poco. Una centésima en una sola validación no separa a las dos: eso se ve en la clase 11.2.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
