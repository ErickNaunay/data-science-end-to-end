# 13.2 Monitoreo I: sistema y rendimiento del modelo

> Objetivo: saber si el servicio responde y si el modelo acierta, uniendo cada predicción con lo que pasó después.

**Lectura previa:** ["Monitoring Distributed Systems"](https://sre.google/sre-book/monitoring-distributed-systems/), Site Reliability Engineering, Google.

**Referencias:**

- [Machine learning model monitoring: Best practices (Datadog)](https://www.datadoghq.com/blog/ml-model-monitoring-in-production-best-practices/)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 8: Data Distribution Shifts and Monitoring

## Contexto

### Tres niveles

| Nivel | Pregunta | Métricas | Cuándo se sabe |
|---|---|---|---|
| Sistema | ¿El servicio responde? | Latencia, errores, peticiones, saturación | En el momento |
| Datos y predicciones | ¿Lo que llega y lo que sale es como antes? | Nulos, proporción de alertas, deriva | El mismo día |
| Modelo | ¿Acierta? | MAE, recall, costo | Cuando llega la verdad |

Un servicio puede responder en 5 milisegundos, sin un solo error, y equivocarse en todas las tarifas. Por eso el tablero necesita los tres niveles.

### Latencia, errores y saturación

El promedio no muestra a los que más esperan. Usa percentiles: el p50 es lo que espera una persona típica, y el p95 es el tiempo que solo superan 5 de cada 100. Separa los errores 4xx, que son de quien llama, de los 5xx, que son de tu servicio. La saturación es cuánta memoria y CPU estás usando, y te avisa antes de que el servicio se ponga lento.

### Comparar con lo que pasó

Para saber si el modelo acertó, unes cada predicción con lo que pasó después, usando el identificador. No las unas por la hora ni por el orden de las filas, porque los resultados llegan en otro orden.

### Mientras no se conoce el resultado

Puedes mirar cuántos casos marca el modelo. Si siempre marca cerca del 8% y hoy marca el 2%, algo cambió, aunque todavía no sepas si acierta. Revisa primero lo que está de tu lado: la versión del modelo, el umbral y el código que calcula las columnas. Después mira si llegan otros casos.

### Semanas maduras

El resultado real puede tardar. Un fraude se confirma hasta 21 días después. Si hoy mides la semana pasada, todavía faltan fraudes por confirmar y parece que el modelo falla. Una semana está madura cuando ya pasaron esos 21 días desde su último día. Las que no están maduras se muestran en gris o no se muestran.

### Alertas

Una buena alerta dice desde qué valor suena, quién la atiende y qué tiene que hacer. Si suena todas las noches, nadie la mira. Haz que suene solo si el problema dura dos horas seguidas y si afecta a los usuarios.

### Meta del servicio

```
presupuesto de error = (1 − meta) × peticiones
```

| Término | Qué es | Ejemplo |
|---|---|---|
| SLI | Lo que mides | Proporción de peticiones que responden bien |
| SLO | La meta de tu equipo | Al menos 98%, cada mes |
| SLA | Lo que prometes en un contrato | 95%, o se devuelve parte del pago |

La meta también dice cuántos errores se permiten. Si la meta es 98% y hay 1 millón de peticiones al mes, puede haber 20 000 errores. Eso se llama presupuesto de error. Si se gasta en la primera semana, el equipo deja de publicar cambios que no sean urgentes.

Las métricas avisan que algo pasa, los logs dicen qué pasó en cada petición y las trazas muestran en qué paso se fue el tiempo.

## Ejercicio 1: tablero del servicio de tarifas

**Carpeta:** [`ejercicio1/`](./starter/ejercicio1/).

1. Entrena el modelo con `python entrenar.py` y abre `tablero.ipynb`.
2. En `servicio.py`, mide la latencia de cada petición (`TODO 1`). Reinicia el kernel y corre todo.
3. Une las predicciones con los cobros por identificador (`TODO 2`).
4. Marca las semanas maduras (`TODO 3`).
5. Pon la alerta en 1.5 veces la referencia (`TODO 4`).
6. Busca qué grupo de viajes explica el salto del 16 de noviembre (`TODO 5`).

## Ejercicio 2: métricas de sistema

**Notebook:** [`metricas_de_sistema.ipynb`](./starter/ejercicio2/metricas_de_sistema.ipynb), con una semana de peticiones a tres réplicas.

1. Arma la tabla por hora: peticiones, p50, p95 y errores 5xx.
2. Calcula la disponibilidad por día.
3. Encuentra las horas fuera del acuerdo.
4. Alerta solo con dos horas seguidas.
5. Encuentra la réplica responsable y dibuja el tablero.

## Ejercicio 3: predicción y verdad

**Notebook:** [`prediccion_y_verdad.ipynb`](./starter/ejercicio3/prediccion_y_verdad.ipynb), con 5874 pagos y sus contracargos.

1. Une por identificador sin perder pagos.
2. Encuentra las semanas maduras.
3. Calcula el recall y la precisión de cada semana.
4. Encuentra la semana con alerta.
5. Busca una señal que se conozca el mismo día.

La última celda de los ejercicios 2 y 3 dice `OK` o `revisa` por cada paso.

## Preguntas

**1.** Un modelo de fraude marca cada semana cerca del 8% de los pagos. Esta semana marcó el 2%. El servicio responde bien, y los pagos que llegan se parecen a los de siempre. Los fraudes se confirman en 30 días. ¿Qué haces hoy?

- A) Nada, porque si el modelo marca menos pagos es que esta semana hubo menos fraude.
- B) Entreno otra vez el modelo con los pagos de esta semana.
- C) Reviso si cambió la versión del modelo, el umbral o la forma de calcular las columnas.
- D) Espero 30 días, porque antes no se puede saber nada.

<details><summary>Respuesta</summary>

**C.** Todavía no puedes medir si el modelo acierta, pero ya sabes que algo cambió. Si llegan los mismos pagos y la respuesta es otra, lo primero es revisar lo que está de tu lado. Entrenar con esta semana usaría pagos sin confirmar, que cuentan como buenos.

</details>

**2.** Un fraude se confirma cuando el cliente reclama, y eso puede tardar 30 días. En los pagos de hace dos meses, el modelo encontró 70 de cada 100 fraudes. En los de la última semana, 20 de cada 100. ¿El modelo empeoró?

- A) Sí, porque los fraudes cambiaron. Hay que entrenar con los pagos de la última semana.
- B) No, pero hay que bajar el umbral hasta que vuelva a encontrar 70.
- C) Sí, y mucho. Hay que volver a la versión anterior hoy mismo.
- D) Todavía no se sabe, porque faltan reclamos de la última semana.

<details><summary>Respuesta</summary>

**D.** Se compara una semana incompleta con una completa. Reentrenar con ella enseñaría como buenos los fraudes que aún no se reclaman. Para no esperar a ciegas, se mira la proporción de alertas, que se conoce el mismo día.

</details>

**3.** Un servicio responde en 40 milisegundos en promedio. El p95 es de 2100 milisegundos. El equipo dice que el servicio es rápido. ¿Qué le muestras?

- A) Que el promedio está mal, porque debería ser parecido al p95.
- B) Que 5 de cada 100 peticiones tardan más de 2 segundos.
- C) Que la petición más lenta de todas tardó 2 segundos.
- D) Que 95 de cada 100 peticiones tardan más de 2 segundos.

<details><summary>Respuesta</summary>

**B.** El p95 es el tiempo que superan 5 de cada 100 peticiones. El promedio lo esconde, porque las otras 95 son muy rápidas. Hay que ver qué tienen en común las lentas: una réplica, una hora o un tipo de petición.

</details>

**4.** Tu equipo se comprometió a que el 99.5% de las peticiones del mes respondan bien. Hay 2 millones de peticiones al mes. Hoy es día 10 y ya hubo 8000 errores, casi todos por dos cambios que salieron mal. El equipo quiere publicar tres cambios más esta semana. ¿Qué recomiendas?

- A) Esperar, porque en todo el mes solo puede haber 10 000 errores.
- B) No publicar nada más este año, porque la meta ya no se cumplió.
- C) Publicarlos, y subir la meta a 99.9% para que tengan más cuidado.
- D) Publicarlos, porque 8000 errores de 2 millones son 0.4% y el límite es 0.5%.

<details><summary>Respuesta</summary>

**A.** El 0.5% de 2 millones son 10 000 errores para todo el mes. Ya se usaron 8000 y faltan 20 días. El 0.4% engaña, porque compara los errores de 10 días con las peticiones de 30.

</details>

**5.** En la mañana, las respuestas 422 de un servicio suben de 1% a 18%. Las 5xx siguen en 0% y la latencia es la de siempre. ¿Dónde buscas primero?

- A) En el último cambio del modelo, porque una versión nueva puede rechazar más casos.
- B) En la memoria de las réplicas, porque el servicio rechaza peticiones cuando no puede atenderlas.
- C) En la aplicación que llama al servicio, porque empezó a enviar datos que no cumplen el contrato.
- D) En los datos de entrenamiento, porque el modelo ya no reconoce los casos que llegan.

<details><summary>Respuesta</summary>

**C.** El 422 significa que la petición no pasó la validación, y eso ocurre antes de llegar al modelo. Lo más común es una versión nueva de la aplicación. Los registros muestran qué campo falla. También conviene revisar si alguien cambió el contrato del servicio.

</details>

**6.** Un modelo estima tarifas de taxi. Su error por semana fue de 1.0, 1.1, 4.2 y 4.3 dólares. El servicio no tiene fallas. En los viajes al aeropuerto, que tienen precio fijo, el error no cambió. En los demás viajes subió de golpe. ¿Qué revisas primero?

- A) Si el servicio dejó de usar el modelo y está respondiendo con la fórmula de respaldo.
- B) Si el modelo se desgastó porque no se entrenó en un mes.
- C) Si los viajes al aeropuerto dejaron de registrarse.
- D) Si subió la tarifa por kilómetro en la tercera semana.

<details><summary>Respuesta</summary>

**D.** El error subió de una semana a otra, y solo donde el precio depende de la distancia. Un desgaste sería de a poco. Si respondiera la fórmula, también habría cambiado el error del aeropuerto. Separar el error por grupo fue lo que mostró la causa.

</details>

## Entrega

Los notebooks de los ejercicios 2 y 3 con la salida guardada. Al final del ejercicio 2 escribe en dos líneas qué falló, cuándo y en qué réplica.
