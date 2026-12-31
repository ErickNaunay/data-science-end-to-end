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

### Temporada

Un cambio que se repite cada año no es deriva. En diciembre se vende distinto que en mayo, y el modelo puede haberlo aprendido. La referencia tiene que ser comparable: se mide diciembre contra el diciembre anterior.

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

**1.** El PSI de todas las columnas de un modelo de precios está por debajo de su umbral. En la misma semana, su error se triplicó. El servicio no tiene fallas. ¿Qué explicación es más probable?

- A) El umbral del PSI es muy alto. Con uno más bajo se habría detectado el cambio.
- B) No pasó nada: el PSI confirma que los datos son los mismos, y el error va a volver a su nivel.
- C) Llegan casos distintos a los del entrenamiento. Es una deriva de datos que el PSI no alcanzó a medir.
- D) Llegan los mismos tipos de casos y ahora tienen otro resultado. Es una deriva conceptual.

<details><summary>Respuesta</summary>

**D.** El PSI compara las entradas con las del entrenamiento y no mira el resultado. Si las entradas son iguales y el error sube, cambió la relación entre las dos: por ejemplo, el mismo viaje ahora cuesta más. Para verlo hacen falta los resultados reales.

</details>

**2.** Un servicio recibe 3 millones de filas por semana. La prueba KS encuentra diferencias significativas en las 30 columnas, todas con p menor a 0.001. El PSI de todas es menor a 0.01, y el error del modelo no cambió. ¿Qué haces?

- A) Quitar las columnas con el menor valor p, porque son las que más cambiaron.
- B) Reentrenar, porque las 30 columnas cambiaron y el error va a subir pronto.
- C) Nada con el modelo: las diferencias existen, pero son tan pequeñas que no lo afectan.
- D) Bajar el nivel de la prueba a 0.0001, para que dejen de aparecer las 30 alertas.

<details><summary>Respuesta</summary>

**C.** Con 3 millones de filas, KS detecta cambios mínimos. El valor p dice si hay una diferencia, no si es grande. Para decidir se mira el tamaño, con el PSI, y el error. Cambiar el nivel de la prueba no resuelve nada con tantas filas.

</details>

**3.** El 1 de marzo subió el precio del combustible y cambió la relación entre distancia y costo de envío. Hoy es 1 de abril. Tienes 24 meses de historial y el último mes incluye 12 000 envíos. ¿Con qué datos entrenas al challenger?

- A) Con los 24 meses, porque un modelo entrenado con más datos siempre comete menos errores.
- B) Con los de marzo, si alcanzan, y lo comparo con el champion en envíos recientes.
- C) Con los 23 meses anteriores a marzo, porque marzo es un mes raro y puede confundir al modelo.
- D) Con una muestra al azar de los 24 meses, para que todos los meses pesen lo mismo.

<details><summary>Respuesta</summary>

**B.** Solo marzo contiene la relación nueva. Con todo el historial, 23 de cada 24 envíos enseñan la anterior. Si un mes no alcanza, se usa más historial y se da más peso a lo reciente.

</details>

**4.** El PSI de la edad pasa de 0.02 a 1.4 de un día al otro. Al mirar la columna, el 30% de las edades es 0. El día anterior no había ninguna. ¿Qué haces primero?

- A) Busco el error en el pipeline: quizá las edades vacías se guardan como 0.
- B) Subo el umbral del PSI, porque la población de clientes ahora es más joven.
- C) Quito la edad del modelo, porque dejó de ser una columna confiable.
- D) Reentreno con los datos nuevos, porque un PSI de 1.4 muestra que la población cambió.

<details><summary>Respuesta</summary>

**A.** Un cliente de 0 años no existe, y las poblaciones no cambian un 30% en un día. Reentrenar enseñaría ese error al modelo. Se corrige la carga y se vuelven a calcular las predicciones de ese día.

</details>

**5.** Una heladería mide la deriva de su modelo cada mes contra el promedio del año. En diciembre y enero, el PSI de las ventas siempre supera el umbral, y cada año el equipo reentrena por esa alerta. El error no sube en esos meses. ¿Qué cambias?

- A) El modelo: entreno uno para esos dos meses y otro para el resto del año.
- B) El umbral: lo subo hasta que diciembre y enero dejen de superarlo.
- C) La referencia: comparo cada mes con el mismo mes del año anterior.
- D) La frecuencia: mido la deriva una vez al año, para que la temporada se compense.

<details><summary>Respuesta</summary>

**C.** Es un cambio que se repite cada año y el modelo ya lo conoce. Contra el promedio anual, cada verano parece una deriva. Si subes el umbral para todos los meses, un cambio real en mayo pasa sin aviso.

</details>

**6.** Un equipo automatiza todo: cuando hay deriva, el sistema reentrena, compara al challenger con el champion en los datos recientes y, si gana, lo publica sin revisión. ¿Qué situación pone en riesgo este diseño?

- A) Que haya deriva dos meses seguidos: el sistema entrena dos modelos y no sabe cuál elegir.
- B) Que los datos recientes estén dañados: el challenger aprende el error y gana la comparación.
- C) Que el challenger pierda la comparación: el sistema se queda sin un modelo que publicar.
- D) Que el champion sea mejor en datos antiguos: el sistema nunca lo va a comparar con ellos.

<details><summary>Respuesta</summary>

**B.** El entrenamiento y la comparación usan los mismos datos dañados, así que la prueba no lo detecta. Hacen falta controles de calidad antes de entrenar y una persona que apruebe y pregunte por la causa.

</details>

## Entrega

Los notebooks de los ejercicios 2 y 3 con la salida guardada. Al final del ejercicio 3 escribe en tres líneas qué le recomiendas al hospital.
