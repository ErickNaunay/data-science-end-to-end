# 07.1 Procesamiento en tiempo real con Kafka

> Objetivo: publicar y consumir eventos con particiones y grupos de consumidores, tratar repetidos y eventos tardíos, y decidir si un caso necesita streaming.

**Lectura previa:** ["Streaming 101: The world beyond batch"](https://www.oreilly.com/radar/the-world-beyond-batch-streaming-101/), Tyler Akidau, Google. Lee hasta "Data processing patterns".

**Referencias:**

- [Introduction (Apache Kafka)](https://kafka.apache.org/intro)
- [Introduction to streaming for data scientists (Chip Huyen)](https://huyenchip.com/2022/08/03/stream-processing-for-data-scientists.html)

## Contexto

| Pieza | Qué es |
|---|---|
| Tópico | Un registro de eventos en orden de llegada. Leer un evento no lo borra |
| Partición | Una parte del tópico. El orden se garantiza solo dentro de ella |
| Clave | Los eventos con la misma clave van a la misma partición |
| Offset | La posición de un evento en su partición |
| Grupo de consumidores | Procesos que se reparten las particiones de un tópico |

### Particiones y grupos

Dentro de un grupo, cada partición la lee un solo consumidor. Con 4 particiones y 6 consumidores, 2 no hacen nada. Si el grupo se atrasa y ya hay uno por partición, hay que hacer más rápido el proceso o aumentar las particiones.

Dos grupos distintos leen los mismos eventos y cada uno lleva sus offsets. Así Fraude y Atención al Cliente no se afectan.

El **lag** es cuántos eventos le faltan a un grupo: el offset final de la partición, donde va a entrar el próximo evento, menos el confirmado, que es el próximo que va a leer el grupo. Si crece, el grupo no alcanza a procesar lo que llega.

### Repetidos

Por defecto, Kafka entrega cada evento **al menos una vez**. Hay dos fuentes de repetidos:

- El productor no recibió respuesta y envió otra vez.
- El consumidor procesó un evento y falló antes de confirmar el offset.

El consumidor tiene que tolerarlos. Guarda la clave del hecho, no la del envío, y descarta lo que ya procesó.

### Hora del evento y hora de llegada

Un pago de las 10:01 puede llegar a las 10:06. Para saber qué pasó a las 10:01, agrupa por la hora del evento. Eso obliga a decidir cuánto esperar: con una tolerancia de 10 minutos, lo que llega después se guarda aparte y se corrige con otro proceso.

Una ventana junta los eventos de un periodo, por ejemplo de 15:00 a 15:10. La tolerancia, llamada watermark, dice cuánto se espera después de que la ventana termina. Con 5 minutos, esa ventana se cierra a las 15:15.

### Brokers y réplicas

Un clúster tiene varias máquinas, llamadas brokers. Cada partición vive en un broker, que es su líder. El factor de replicación dice cuántas copias hay en total: con 3, si el líder se apaga, otro broker con una copia toma su lugar. Con 1, esa partición deja de estar disponible.

### Batch o streaming

La pregunta es cuánto pierde el negocio si la respuesta llega más tarde. Un fraude que se detecta mañana ya se cobró. Un reporte semanal no gana nada con eventos en segundos. El streaming cuesta más de operar, y por eso se justifica con la decisión que cambia.

## Preparación

El laboratorio usa Redpanda, que habla el mismo protocolo que Kafka y se levanta con un solo contenedor. Desde `starter/`:

```
docker compose up -d
```

## Ejercicio 1: seguimiento de entregas

**Archivos:** [`ejercicio1_productor.py`](./starter/ejercicio1_productor.py), [`ejercicio1_consumidor.py`](./starter/ejercicio1_consumidor.py) y [`ejercicio1_grupo.py`](./starter/ejercicio1_grupo.py).

1. Corre el productor. Los eventos de un mismo pedido caen en particiones distintas. Agrega la clave (`TODO 1`).
2. Corre el consumidor. No lee nada, porque un grupo nuevo empieza al final del tópico (`TODO 2`).
3. Confirma los offsets después de procesar (`TODO 3`). Mira el lag que imprime al final.
4. Descarta los repetidos con la clave del hecho (`TODO 4`).
5. Cuenta cada evento en la ventana en que ocurrió y separa los tardíos (`TODO 5`).
6. Corre el consumidor con otro grupo: recibe todo otra vez. Después corre `python3 ejercicio1_grupo.py 6` y mira cuántos consumidores quedan sin partición.

Usa un nombre de grupo distinto cada vez que quieras leer desde el inicio: `python3 ejercicio1_consumidor.py seguimiento2`.

## Ejercicio 2: particiones y grupos de consumidores

**Archivo:** [`ejercicio2_grupos.py`](./starter/ejercicio2_grupos.py), con lecturas de sensores.

1. Crea un tópico con 3 particiones.
2. Publica las lecturas de forma que las de un sensor queden en orden.
3. Escribe la función que lee el tópico completo con un grupo y confirma los offsets.
4. Di cuántos consumidores sobran en un grupo de 8.
5. Calcula el lag de un grupo.

## Ejercicio 3: repetidos y eventos tardíos

**Archivo:** [`ejercicio3_pagos.py`](./starter/ejercicio3_pagos.py), con pagos que llegan repetidos y en desorden.

1. Descarta los pagos repetidos.
2. Calcula a qué ventana de 10 minutos pertenece una hora.
3. Suma el monto en la ventana en que ocurrió cada pago.
4. Separa los que llegan más de 15 minutos tarde.
5. Confirma cada offset después de procesarlo.

Los ejercicios 2 y 3 terminan con `OK` o `revisa` por cada paso.

## Preguntas

**1.** Un tópico de Kafka tiene 12 particiones. El grupo que lo lee tiene 12 consumidores, todos activos, y el lag crece cada hora. Alguien quiere agregar 6 consumidores al grupo. ¿Qué respondes?

- A) Va a ayudar si los 6 nuevos empiezan por los eventos más viejos, que son los que forman el lag.
- B) Va a ayudar: 18 consumidores procesan una vez y media lo que procesan 12.
- C) No va a ayudar: ya hay un consumidor por partición. Hay que procesar más rápido cada evento.
- D) No va a ayudar: hay que crear un segundo grupo, para que cada uno lea la mitad de los eventos.

<details><summary>Respuesta</summary>

**C.** Dentro de un grupo, cada partición la lee un solo consumidor, así que los 6 nuevos quedarían sin trabajo. Otra salida es agregar particiones. Un segundo grupo recibe otra vez todos los eventos y no le quita trabajo al primero.

</details>

**2.** Un banco publica los movimientos de cada cuenta en un tópico con 8 particiones, sin clave. El sistema a veces procesa un retiro antes que el depósito que lo cubría y rechaza la operación. ¿Qué cambio lo corrige sin perder capacidad?

- A) Publicar con el número de cuenta como clave, para que los movimientos de una cuenta lleguen a la misma partición.
- B) Publicar con la hora del movimiento como clave, para que los más antiguos se lean primero.
- C) Usar un solo consumidor para las 8 particiones, para que reciba los movimientos en el orden en que ocurrieron.
- D) Bajar el tópico a una partición, porque es la única forma de que Kafka mantenga el orden.

<details><summary>Respuesta</summary>

**A.** Kafka mantiene el orden dentro de una partición. No hace falta orden entre cuentas distintas. Una sola partición también ordena, pero deja trabajar a un solo consumidor. La hora como clave separa los movimientos de una misma cuenta.

</details>

**3.** Un consumidor recibe un pago, lo guarda en la base y después confirma el offset. A veces se cae entre los dos pasos, y al volver recibe el mismo pago. ¿Cómo evitas que quede registrado dos veces?

- A) Confirmar el offset antes de guardar, para que Kafka no vuelva a enviar ese pago.
- B) Agregar un segundo consumidor al grupo, para que tome el pago mientras el primero vuelve.
- C) Bajar la retención del tópico, para que el pago ya no esté cuando el consumidor vuelva.
- D) Usar el identificador del pago como clave en la base, para no agregar otra fila.

<details><summary>Respuesta</summary>

**D.** Confirmar antes cambia el problema por uno peor: si se cae en medio, el pago se pierde. Se acepta que un evento llegue más de una vez y se hace que guardarlo dos veces dé el mismo resultado.

</details>

**4.** Un clúster de Kafka tiene 3 brokers. El tópico `ventas` tiene una sola copia de cada partición. Un broker se apaga durante una hora. El equipo dice que no importa, porque quedan otros dos. ¿Tiene razón?

- A) No: todo el tópico se detiene, porque Kafka necesita los 3 brokers activos para funcionar.
- B) Sí: Kafka reparte las particiones de ese broker entre los otros dos apenas detecta que se apagó.
- C) No: las particiones que estaban solo en ese broker no se pueden leer ni escribir.
- D) Sí: los productores guardan los eventos y los envían cuando el broker vuelve, sin límite de tiempo.

<details><summary>Respuesta</summary>

**C.** Tener tres máquinas no copia los datos. La copia se configura en el tópico con el factor de replicación. Con 3 copias, si falla el broker que era líder de una partición, una réplica toma su lugar.

</details>

**5.** Un sensor mide la temperatura de un camión refrigerado cada minuto. El camión pasa por una zona sin señal y a las 15:20 envía la medición de las 15:02. Las ventanas son de 10 minutos y el sistema espera 15 minutos a los datos atrasados antes de cerrar cada una. ¿Qué pasa con esa medición?

- A) Se descarta, porque la ventana de 15:00 a 15:10 se cerró a las 15:10.
- B) Entra en la ventana de 15:00 a 15:10, que se cierra a las 15:25.
- C) Se descarta, porque llegó 18 minutos después y el sistema espera 15.
- D) Entra en la ventana de 15:20 a 15:30, porque es la que está abierta cuando llega.

<details><summary>Respuesta</summary>

**B.** La ventana se decide con la hora de la medición, no con la de llegada. El sistema espera 15 minutos desde que termina la ventana, es decir, hasta las 15:25. Si hubiera llegado a las 15:30, haría falta otra regla: guardarla aparte o corregir el resultado.

</details>

**6.** Una cadena de tiendas revisa el inventario cada mañana a las 7:00 para pedir a sus proveedores, que entregan al día siguiente. Alguien propone Kafka para tener el inventario al segundo. ¿Qué recomiendas?

- A) Un proceso cada noche: la decisión se toma una vez al día y así hay menos que operar.
- B) Un proceso cada hora: es un punto medio entre los datos de la noche y los datos al segundo.
- C) Kafka: un proceso nocturno puede fallar, y con eventos la información nunca se pierde.
- D) Kafka: con datos al segundo, el pedido de las 7:00 sería más exacto que con los de la noche.

<details><summary>Respuesta</summary>

**A.** A las 7:00, el inventario de la noche es el mismo que el del último segundo si las tiendas están cerradas. La frecuencia depende de cuándo se decide. Cambiaría si las tiendas pudieran pedir varias veces al día.

</details>

## Entrega

Los ejercicios 2 y 3 y la salida de cada script en el mensaje del pull request. Apaga Redpanda con `docker compose down -v`: borra también los eventos guardados.
