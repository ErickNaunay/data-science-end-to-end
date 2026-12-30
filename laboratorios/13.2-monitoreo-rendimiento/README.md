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

Un servicio puede responder en 5 ms, sin un solo error, y equivocarse en todas las tarifas. Por eso el tablero tiene los tres.

### Latencia, errores y saturación

El promedio esconde a los que más esperan. Usa p50 para el usuario típico y p95 para el que espera más. Separa los errores 4xx, que son de quien llama, de los 5xx, que son tuyos. La saturación es cuánta memoria y CPU está en uso: avisa antes de que el servicio se ponga lento.

### Unir con la verdad

Se une por el identificador de la predicción. Nunca por posición ni por hora: la verdad llega en otro orden.

### Semanas maduras

La verdad tarda. Un fraude se confirma hasta 21 días después. Si mides la semana pasada hoy, faltan fraudes y el resultado engaña. Una semana está madura cuando ya pasó la demora máxima desde su último día. Las demás se muestran en gris o no se muestran.

### Alertas

Una buena alerta tiene un límite, un responsable y una acción. Si suena todas las noches, nadie la mira. Pide dos horas seguidas fuera del límite, y ponla en lo que afecta al usuario.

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

**1.** Un modelo predice si un estudiante deja la carrera en el semestre. Estamos en la semana 3 del semestre. ¿Qué puedes medir hoy?

- A) El recall del modelo con los datos de este semestre.
- B) La latencia, los errores y la distribución de las predicciones.
- C) La precisión de las alertas de las tres semanas.
- D) Nada hasta que termine el semestre.

<details><summary>Respuesta</summary>

**B.** La verdad llega al final. Mientras tanto se vigilan el sistema, los datos y lo que el modelo predice.

</details>

**2.** El recall de fraude de la última semana es 20% y el de hace dos meses 70%. Los reclamos tardan hasta 30 días. ¿Qué haces?

- A) Reentrenar hoy, porque el modelo perdió 50 puntos.
- B) Volver a la versión anterior del modelo.
- C) Bajar el umbral hasta recuperar el 70%.
- D) Esperar a que la semana madure antes de concluir.

<details><summary>Respuesta</summary>

**D.** Comparas una semana completa con una incompleta. Para no quedarte a ciegas, mira la proporción de alertas, que se conoce el mismo día.

</details>

**3.** La latencia promedio es 40 ms y el p95 es 2100 ms. ¿Qué significa?

- A) Que 5 de cada 100 usuarios esperan más de 2 segundos.
- B) Que el servicio es rápido y el p95 tiene un error de cálculo.
- C) Que 95 de cada 100 usuarios esperan 2100 ms.
- D) Que el servicio tarda 2100 ms en su peor petición.

<details><summary>Respuesta</summary>

**A.** El promedio no lo muestra. Hay que buscar qué tienen en común esas peticiones: una réplica, una hora o un tipo de entrada.

</details>

**4.** Los errores 422 suben de 1% a 18% en la mañana. Los 5xx siguen en 0%. ¿Dónde buscas primero?

- A) En la memoria de las réplicas del servicio.
- B) En los datos con que se entrenó el modelo.
- C) En la aplicación que llama: cambió lo que manda.
- D) En el umbral de la alerta de latencia.

<details><summary>Respuesta</summary>

**C.** El servicio hizo lo correcto: rechazó datos que no cumplen el contrato. Lo más común es una versión nueva de la aplicación.

</details>

**5.** El MAE por semana es 1.0, 1.1, 4.2 y 4.3. El sistema no tiene errores. En los viajes con tarifa fija el error sigue en 0.3. ¿Qué pasó?

- A) El servicio perdió el modelo y usa el respaldo.
- B) El modelo se degradó de a poco por falta de uso.
- C) Los viajes con tarifa fija dejaron de registrarse.
- D) Cambió la tarifa que no es fija: subió el precio del taxímetro.

<details><summary>Respuesta</summary>

**D.** El salto es de una semana a otra y solo en un grupo. La relación entre distancia y precio cambió. El modelo aprendió la anterior.

</details>

**6.** Unes predicciones y resultados por fecha y hora, y aparecen más filas que predicciones. ¿Por qué?

- A) Porque algunos resultados llegaron antes que la predicción.
- B) Porque dos predicciones de la misma hora se cruzan con dos resultados.
- C) Porque el merge siempre agrega una fila por tabla.
- D) Porque la hora tiene distinto formato en cada tabla.

<details><summary>Respuesta</summary>

**B.** Dos por dos son cuatro. El identificador único da una fila por predicción, y se comprueba comparando el número de filas antes y después.

</details>

## Entrega

Los notebooks de los ejercicios 2 y 3 con la salida guardada. Al final del ejercicio 2 escribe en dos líneas qué falló, cuándo y en qué réplica.
