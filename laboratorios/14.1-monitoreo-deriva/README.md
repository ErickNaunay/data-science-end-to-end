# 14.1 Monitoreo II: deriva y reentrenamiento

> Objetivo: distinguir si cambiaron los datos o la relación con el resultado, y decidir cuándo y con qué datos reentrenar.

**Lectura previa:** ["Data Distribution Shifts and Monitoring"](https://huyenchip.com/2022/02/07/data-distribution-shifts-and-monitoring.html), Chip Huyen, 2022. Lee "Data Distribution Shifts" y "Monitoring and Observability".

**Referencias:**

- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 9: Continual Learning and Test in Production
- [Failing Loudly: An Empirical Study of Methods for Detecting Dataset Shift (Rabanser y otros, 2019)](https://arxiv.org/abs/1810.11953)

## Contexto

### Dos tipos de deriva

Hay deriva cuando lo que pasa en producción deja de parecerse a los datos con que entrenaste. Puede cambiar de dos formas:

| | Deriva de datos | Deriva conceptual |
|---|---|---|
| Qué cambia | Los casos que llegan | El resultado de esos casos |
| Ejemplo | En un feriado hay más viajes al aeropuerto | El taxímetro sube 21% y el mismo viaje cuesta más |
| Cómo se ve | Con el PSI y pruebas estadísticas | El error sube aunque lleguen los mismos casos |
| ¿Hay que esperar el resultado real? | No | Sí |

También puede cambiar solo cuántos casos hay de cada resultado. Por ejemplo, en diciembre hay más fraudes, pero son del mismo tipo de siempre. Se corrige ajustando las probabilidades, sin entrenar otra vez.

La deriva de datos no siempre es un problema. En el feriado el error puede hasta bajar, porque la tarifa del aeropuerto es fija y el modelo la conoce bien. La deriva conceptual sí daña el modelo, y el PSI no la muestra.

### PSI y pruebas

El PSI mide qué tan distintos son los datos de hoy de los de referencia:

```
PSI = Σ (actual − referencia) × ln(actual / referencia)
```

Primero divides la columna en grupos. Si es numérica, usas 10 rangos con la misma cantidad de casos de la referencia. Si es una categoría, cada una es un grupo. Después comparas qué proporción de los casos cae en cada grupo, antes y ahora. Si nada cambió, el PSI es 0.

Las pruebas KS y chi-cuadrado dicen si el cambio puede ser casualidad:

- **KS**, para números: la mayor distancia entre las dos distribuciones acumuladas.
- **Chi-cuadrado**, para categorías: Σ (observado − esperado)² / esperado.

Conviene mirar las dos cosas:

- Con millones de filas, estas pruebas avisan hasta por un cambio mínimo. El PSI dice si el cambio es grande.
- Con pocas filas, el PSI de una semana normal no es exactamente 0. Por eso calculas tu propio umbral, midiendo el PSI de muchas semanas normales.

### Calibración en producción

Divide el promedio real para el promedio que estimó el modelo. Si da cerca de 1, el modelo está bien calibrado. Si se aleja, está estimando de más o de menos, aunque siga ordenando bien los casos. El ROC AUC no muestra este problema.

### Reentrenar

1. **Busca la causa.** Si fue un error en los datos, corrige los datos. Si entrenas otra vez, el modelo aprende el error.
2. **Elige los datos.** Si cambió el precio, los datos de antes le enseñan al modelo el precio viejo. Usa los de después del cambio, o dales más peso.
3. **Compara.** El modelo nuevo tiene que ganarle al actual, con la regla de la clase 13.1.
4. **Pide aprobación.** Una persona lo revisa antes de que pase a producción.

Si las cosas cambian de a poco, puedes entrenar cada cierto tiempo. Si cambian de golpe, es mejor entrenar cuando suena una alerta. Muchos equipos hacen las dos cosas.

### Cuando falla en un solo grupo

Si el error sube en una ciudad y en las demás no, el promedio casi no cambia. Mide por grupo. Entrena con casos recientes de ese grupo, y comprueba que el modelo nuevo mejore ahí y que no empeore en los demás.

### Temporada

Si un cambio se repite todos los años, el modelo ya lo puede conocer. En diciembre siempre se vende distinto que en mayo. Por eso compara diciembre con el diciembre anterior, no con el promedio del año.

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

**1.** El PSI mide si están llegando datos distintos a los del entrenamiento. En un modelo de precios, el PSI de todas las columnas es normal, pero esta semana el error se triplicó. El servicio no tiene fallas. ¿Qué es lo más probable?

- A) Llegan casos distintos, y el PSI no los alcanzó a ver.
- B) Llegan los mismos casos de siempre, pero ahora tienen otro precio.
- C) No pasa nada: si el PSI es normal, el error va a volver a bajar.
- D) El umbral del PSI es muy alto y hay que bajarlo.

<details><summary>Respuesta</summary>

**B.** El PSI mira los datos que entran, no el resultado. Si entran los mismos casos y el error sube, lo que cambió es el resultado: por ejemplo, el mismo viaje ahora cuesta más. Se llama deriva conceptual, y solo se ve cuando llegan los precios reales.

</details>

**2.** Un servicio recibe 3 millones de filas por semana. La prueba KS dice que las 30 columnas cambiaron, con p menor a 0.001 en todas. El PSI de todas es casi cero y el error del modelo es el de siempre. ¿Qué haces?

- A) Quito las columnas que más cambiaron según KS.
- B) Entreno otra vez, porque las 30 columnas cambiaron.
- C) Nada, porque los cambios son muy pequeños.
- D) Le pido a KS un p menor a 0.0001, para que deje de avisar.

<details><summary>Respuesta</summary>

**C.** Con millones de filas, KS encuentra hasta la diferencia más pequeña. El p-valor dice si hubo un cambio, no si es grande. Para eso está el PSI, y sobre todo el error del modelo.

</details>

**3.** El 1 de marzo subió el combustible, y desde ese día cada kilómetro de envío cuesta más. Hoy es 1 de abril. Tienes los envíos de los últimos 24 meses, y en marzo hubo 12 000. ¿Con qué datos entrenas el modelo nuevo?

- A) Con los de marzo, que ya tienen el precio nuevo.
- B) Con los 23 meses anteriores, porque marzo fue un mes raro.
- C) Con una muestra al azar de los 24 meses.
- D) Con los 24 meses, porque mientras más datos, mejor.

<details><summary>Respuesta</summary>

**A.** Solo los envíos de marzo tienen el precio nuevo. Si usas los 24 meses, casi todos los ejemplos le enseñan el precio viejo. Si marzo no alcanzara, puedes usar más meses y darles menos peso.

</details>

**4.** De un día para otro, el PSI de la columna `edad` sube muchísimo. Miras los datos: el 30% de las edades es 0. Ayer no había ninguna. ¿Qué haces primero?

- A) Quito la edad del modelo, porque ya no es confiable.
- B) Busco un error en la carga de los datos.
- C) Subo el umbral del PSI, porque ahora hay clientes más jóvenes.
- D) Entreno otra vez, porque los clientes cambiaron.

<details><summary>Respuesta</summary>

**B.** No existen clientes de 0 años. Lo más probable es que las edades vacías se estén guardando como 0. Si entrenas otra vez, el modelo aprende ese error. Se corrige la carga y se calculan otra vez las predicciones de hoy.

</details>

**5.** Una heladería revisa cada mes si sus ventas se parecen al promedio del año. En diciembre y enero siempre salta la alerta, y el equipo entrena otra vez el modelo. Pero en esos meses el modelo no se equivoca más. ¿Qué cambias?

- A) Subo el límite de la alerta hasta que deje de saltar.
- B) Reviso una vez al año en lugar de cada mes.
- C) Entreno un modelo solo para diciembre y enero.
- D) Comparo diciembre con el diciembre del año anterior.

<details><summary>Respuesta</summary>

**D.** En esos meses siempre se vende más, y el modelo ya lo sabe. Comparar con el promedio del año hace que cada verano parezca un problema. Si subes el límite, un cambio de verdad en mayo pasa sin que nadie se entere.

</details>

**6.** Un modelo estima la demora de los pedidos en diez ciudades. En Cuenca cerraron una avenida, y ahí el error pasó de 6 a 19 minutos. En las otras nueve sigue igual. El error de todas juntas subió apenas de 7 a 8. ¿Qué haces?

- A) Nada, porque el error de todas las ciudades juntas casi no cambió.
- B) Entreno con pedidos de Cuenca posteriores al cierre, y mido el error en esa ciudad.
- C) Entreno con los pedidos de Cuenca de los tres últimos años, para tener más ejemplos.
- D) Sumo un minuto a la demora estimada en todas las ciudades.

<details><summary>Respuesta</summary>

**B.** El promedio esconde lo que pasa en Cuenca, que tiene pocos pedidos. Los años anteriores enseñan una ruta que ya no existe. Se entrena con lo que pasó desde el cierre, y se comprueba en Cuenca y también en las otras nueve, para no dañar lo que funciona.

</details>

## Entrega

Los notebooks de los ejercicios 2 y 3 con la salida guardada. Al final del ejercicio 3 escribe en tres líneas qué le recomiendas al hospital.
