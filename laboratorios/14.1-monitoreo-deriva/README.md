# 14.1 Monitoreo II: deriva y reentrenamiento

> Objetivo: distinguir si cambiaron los datos o la relación con el resultado, y decidir cuándo y con qué datos reentrenar.

**Lectura previa:** ["Data Distribution Shifts and Monitoring"](https://huyenchip.com/2022/02/07/data-distribution-shifts-and-monitoring.html), Chip Huyen, 2022. Lee "Data Distribution Shifts" y "Monitoring and Observability".

**Referencias:**

- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 9: Continual Learning and Test in Production
- [Failing Loudly: An Empirical Study of Methods for Detecting Dataset Shift (Rabanser y otros, 2019)](https://arxiv.org/abs/1810.11953)

## Contexto

### Dos tipos de deriva

| | Deriva de datos | Deriva conceptual |
|---|---|---|
| Qué cambia | Lo que llega | La relación entre lo que llega y el resultado |
| Ejemplo | Un feriado, con más viajes al aeropuerto | El taxímetro sube 21% |
| Cómo se ve | PSI y pruebas estadísticas | El error sube con las mismas entradas |
| Necesita la verdad | No | Sí |

También puede cambiar solo la proporción de los resultados, P(Y): por ejemplo, más fraudes en diciembre con los mismos patrones de siempre. Se nota en la proporción real y se corrige recalibrando.

Una deriva de datos no siempre daña el modelo. En el feriado el error puede bajar, porque la tarifa del aeropuerto es fija. La deriva conceptual sí lo daña, y el PSI no la ve.

### PSI y pruebas

El PSI mide el tamaño del cambio:

```
PSI = Σ (actual − referencia) × ln(actual / referencia)
```

Se suma sobre las casillas, con la proporción de casos que cae en cada una. En una columna numérica, las casillas son los deciles de la referencia. En una categórica, cada categoría es una casilla. Si nada cambia, da 0.

KS y chi-cuadrado dicen si el cambio puede ser azar. Se usan juntos:

- Con millones de filas, cualquier diferencia mínima da un valor p casi cero. El PSI dice si importa.
- Con pocas filas, el PSI de una semana normal ya es mayor a 0. El umbral se calcula con muestras de la propia referencia.

### Calibración en producción

Compara el promedio real con el promedio estimado. Si el modelo ordena igual que antes y la proporción se aleja de 1, la calibración se rompió. El ROC AUC no lo muestra.

### Reentrenar

1. **Causa.** Si fue un error en los datos, se corrige el dato. Reentrenar lo aprendería.
2. **Datos.** Si la relación cambió, los datos anteriores enseñan la regla vieja. Se usan los de después del cambio, o se les da más peso.
3. **Comparación.** El nuevo modelo pasa por la misma regla que cualquier challenger.
4. **Aprobación.** Una persona lo aprueba antes de producción.

Reentrenar por calendario sirve si el cambio es lento. Reentrenar por alerta sirve si es brusco. Muchos equipos usan los dos.

## Ejercicio 1: tarifas de noviembre

**Notebook:** [`deriva_y_reentrenamiento.ipynb`](./starter/ejercicio1/deriva_y_reentrenamiento.ipynb).

1. Programa el PSI y mide cuatro semanas y un feriado (`TODO 1`).
2. Calcula el umbral con muestras normales (`TODO 2`).
3. Agrega KS y chi-cuadrado (`TODO 3`).
4. Compara lo real con lo estimado en cada grupo (`TODO 4`).
5. Reentrena con todo el historial y solo desde el cambio (`TODO 5`). Compara los dos con el champion.
6. Lee `flow_reentrenamiento.yml`: Kestra mide cada lunes, entrena si hay alerta y espera una aprobación.

## Ejercicio 2: PSI y su prueba de respaldo

**Notebook:** [`psi_y_pruebas.ipynb`](./starter/ejercicio2/psi_y_pruebas.ipynb), con solicitudes de crédito.

1. Reparte cada columna en casillas.
2. Programa el PSI.
3. Calcula el umbral de cada columna.
4. Elige la prueba de cada tipo de columna.
5. Di qué semanas y qué columnas cambiaron.

## Ejercicio 3: deriva conceptual, calibración y reentrenamiento

**Notebook:** [`deriva_conceptual.ipynb`](./starter/ejercicio3/deriva_conceptual.ipynb), con reingresos hospitalarios.

1. Revisa si cambiaron los pacientes.
2. Mide el orden y la calibración de cada mes.
3. Escribe el diagnóstico.
4. Reentrena con dos ventanas de datos.
5. Decide si se promueve.

La última celda de los ejercicios 2 y 3 dice `OK` o `revisa` por cada paso.

## Preguntas

**1.** El PSI de todas las columnas está bajo el umbral y el error del modelo se triplicó en una semana. ¿Qué pasó?

- A) Nada: el PSI confirma que el modelo está bien.
- B) Deriva conceptual: las entradas son iguales y el resultado no.
- C) Deriva de datos en una columna que no se midió.
- D) El umbral del PSI está muy alto y hay que bajarlo.

<details><summary>Respuesta</summary>

**B.** El PSI solo mira las entradas. Con el mismo tipo de casos y otro resultado, cambió la relación.

</details>

**2.** Con 3 millones de filas por semana, KS da p < 0.001 en 30 de 30 columnas. El PSI de todas es menor a 0.01. ¿Qué haces?

- A) Reentrenar, porque las 30 columnas cambiaron.
- B) Bajar el nivel de KS a 0.05 para tener menos alertas.
- C) Nada: las diferencias son reales y muy pequeñas.
- D) Quitar las 30 columnas del modelo.

<details><summary>Respuesta</summary>

**C.** Con tantas filas la prueba detecta cambios que no afectan a nadie. El PSI mide el tamaño.

</details>

**3.** El precio del combustible sube y la relación entre distancia y costo de envío cambia el 1 de marzo. Es 1 de abril. ¿Con qué datos reentrenas?

- A) Con los de marzo en adelante, si alcanzan, y se compara con el champion.
- B) Con todo el historial, porque más datos siempre es mejor.
- C) Con los datos anteriores a marzo, porque están completos.
- D) Con una muestra al azar de los dos años.

<details><summary>Respuesta</summary>

**A.** El historial tiene muchas más filas de la regla vieja. El modelo aprendería un promedio de las dos. Si un mes no alcanza, se da más peso a lo reciente.

</details>

**4.** Un modelo de riesgo mantiene su ROC AUC en 0.79. Estima 5% de impago en promedio y el real es 11%. ¿Qué parte falla?

- A) El orden de los clientes, porque el AUC es muy bajo.
- B) La calibración: ordena igual y estima menos de la mitad.
- C) La latencia del servicio, porque responde tarde.
- D) La división entre entrenamiento y prueba.

<details><summary>Respuesta</summary>

**B.** Si el banco fija la tasa con esa probabilidad, pierde dinero. Se puede recalibrar sin cambiar el orden.

</details>

**5.** El PSI de `edad` salta de 0.02 a 1.4 de un día al otro. Ahora el 30% de las edades es 0. ¿Qué haces primero?

- A) Reentrenar con los datos nuevos para que aprenda el cambio.
- B) Subir el umbral, porque la población es más joven.
- C) Quitar la edad y volver a entrenar el modelo.
- D) Buscar el error en el pipeline: una edad vacía se guarda como 0.

<details><summary>Respuesta</summary>

**D.** Un salto tan grande y en un valor imposible es un error de datos. Reentrenar enseñaría que existen clientes de cero años.

</details>

**6.** El flujo reentrena solo, compara y promueve sin que nadie lo revise. ¿Cuál es el riesgo principal?

- A) Que aprenda de datos dañados y llegue a producción sin que nadie lo note.
- B) Que el flujo tarde más que con una revisión manual.
- C) Que MLflow se quede sin espacio para las versiones.
- D) Que el champion anterior se borre del registro.

<details><summary>Respuesta</summary>

**A.** Si el dato dañado también está en la comparación, el challenger gana. La aprobación es el punto donde alguien pregunta por la causa.

</details>

## Entrega

Los notebooks de los ejercicios 2 y 3 con la salida guardada. Al final del ejercicio 3 escribe en tres líneas qué le recomiendas al hospital.
