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

### Meta del servicio

| Término | Qué es | Ejemplo |
|---|---|---|
| SLI | Lo que mides | Proporción de peticiones que responden bien |
| SLO | La meta de tu equipo | Al menos 99%, cada mes |
| SLA | Lo que prometes en un contrato | 98%, o se devuelve dinero |

La meta también dice cuántos errores se permiten. Con 99% y 1 millón de peticiones al mes, son 10 000. Si se gastan en la primera semana, el equipo deja de publicar cambios que no sean urgentes.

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

**1.** Un modelo predice qué estudiantes van a dejar la carrera durante el semestre. Es la semana 3 de 16. El rector pregunta si el modelo está funcionando. ¿Qué puedes responder hoy?

- A) Que no se puede decir nada, porque la primera medición posible es al terminar el semestre.
- B) Que el servicio y los datos se ven normales, y que el acierto se conocerá al final.
- C) Que funciona, porque su recall en el semestre anterior fue de 78% y el modelo es el mismo.
- D) Que funciona, porque la mitad de los estudiantes con alerta ya faltó a una clase.

<details><summary>Respuesta</summary>

**B.** Todavía no se sabe quién se va. Mientras tanto se vigila el sistema, la distribución de los datos y lo que predice el modelo. Un cambio brusco ahí avisa antes de que termine el semestre. Faltar a clase no es dejar la carrera.

</details>

**2.** Los fraudes se confirman con los reclamos de los clientes, que tardan hasta 30 días. El recall de los pagos de la última semana es de 20% y el de los pagos de hace dos meses, de 70%. ¿Qué concluyes?

- A) Todavía nada: los pagos de la última semana aún no tienen todos sus reclamos.
- B) Que los fraudes cambiaron, y hay que reentrenar con los pagos de la última semana.
- C) Que el umbral es muy alto, y hay que bajarlo hasta que el recall vuelva a 70%.
- D) Que el modelo perdió 50 puntos, y hay que volver a la versión anterior hoy mismo.

<details><summary>Respuesta</summary>

**A.** Se compara una semana incompleta con una completa. Reentrenar con ella enseñaría como buenos los fraudes que aún no se reclaman. Para no esperar a ciegas, se mira la proporción de alertas, que se conoce el mismo día.

</details>

**3.** La latencia promedio de un servicio es de 40 milisegundos. El p95 es de 2100. El equipo dice que el servicio es rápido. ¿Qué le muestras?

- A) Que la petición más lenta tardó 2.1 segundos, y que un solo caso no es un problema.
- B) Que el servicio tarda 40 milisegundos el 95% del tiempo, y está apagado el resto.
- C) Que 95 de cada 100 peticiones tardan 2.1 segundos, y que el promedio está mal calculado.
- D) Que 5 de cada 100 peticiones tardan 2.1 segundos o más, y que el promedio no lo deja ver.

<details><summary>Respuesta</summary>

**D.** Con miles de peticiones por hora, el 5% son muchas personas esperando. Hay que buscar qué tienen en común: una réplica, una hora o un tipo de entrada. Las trazas ayudan a ver en qué paso se va el tiempo.

</details>

**4.** El objetivo de un servicio es que el 99.5% de las peticiones del mes responda bien. Recibe 2 millones al mes. El día 10 ya acumula 8000 errores, casi todos por dos despliegues con fallas. El equipo quiere publicar tres cambios más esta semana. ¿Qué recomiendas?

- A) Publicar los tres y subir el objetivo a 99.9%, para que el equipo tenga más cuidado.
- B) Frenar los cambios hasta el próximo año, porque el servicio ya no cumple su objetivo.
- C) Frenar los cambios que no son urgentes: el mes permite 10 000 errores y ya se usó el 80%.
- D) Publicar los tres: 8000 errores de 2 millones son 0.4%, y el objetivo permite 0.5%.

<details><summary>Respuesta</summary>

**C.** El 0.5% de 2 millones son 10 000 errores para todo el mes. Quedan 2000 para 20 días. El 0.4% parece dentro del objetivo porque compara los errores de 10 días con las peticiones de 30.

</details>

**5.** En la mañana, las respuestas 422 de un servicio suben de 1% a 18%. Las 5xx siguen en 0% y la latencia es la de siempre. ¿Dónde buscas primero?

- A) En el último cambio del modelo, porque una versión nueva puede rechazar más casos.
- B) En la aplicación que llama al servicio, porque empezó a enviar datos que no cumplen el contrato.
- C) En la memoria de las réplicas, porque el servicio rechaza peticiones cuando no puede atenderlas.
- D) En los datos de entrenamiento, porque el modelo ya no reconoce los casos que llegan.

<details><summary>Respuesta</summary>

**B.** El 422 significa que la petición no pasó la validación, y eso ocurre antes de llegar al modelo. Lo más común es una versión nueva de la aplicación. Los registros muestran qué campo falla. También conviene revisar si alguien cambió el contrato del servicio.

</details>

**6.** El MAE semanal de un modelo de tarifas es 1.0, 1.1, 4.2 y 4.3. No hay errores en el sistema. En los viajes al aeropuerto, que tienen tarifa fija, el error sigue en 0.3. En los demás pasó de 1.1 a 5.0. ¿Qué investigas primero?

- A) Si el modelo se fue desgastando por no haberse reentrenado en un mes.
- B) Si los viajes al aeropuerto dejaron de registrarse desde la tercera semana.
- C) Si el servicio perdió el modelo y está respondiendo con la regla de respaldo.
- D) Si cambió la tarifa por kilómetro entre la segunda y la tercera semana.

<details><summary>Respuesta</summary>

**D.** El error sube de golpe y solo donde el precio depende de la distancia. Un desgaste sería gradual. Si respondiera la regla, el error cambiaría también en el aeropuerto. Separar el error por grupo es lo que permite ver la causa.

</details>

## Entrega

Los notebooks de los ejercicios 2 y 3 con la salida guardada. Al final del ejercicio 2 escribe en dos líneas qué falló, cuándo y en qué réplica.
