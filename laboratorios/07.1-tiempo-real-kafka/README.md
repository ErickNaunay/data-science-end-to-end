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

Dentro de un grupo, cada partición la lee un solo consumidor. Si hay 4 particiones y 6 consumidores, 2 se quedan sin hacer nada. Si el grupo se atrasa y ya hay un consumidor por partición, tienes que procesar más rápido cada evento o agregar particiones.

Dos grupos distintos leen los mismos eventos, y cada uno recuerda por dónde va. Así, si Fraude se atrasa, Atención al Cliente no se entera.

El **lag** es cuántos eventos le faltan por leer a un grupo. Por ejemplo, si el próximo evento va a entrar en la posición 120 y el grupo va a leer la 111, el lag es 9. Si el lag crece, el grupo no alcanza a procesar todo lo que llega.

Para saber cuántas particiones necesitas:

```
particiones = eventos que llegan por segundo / eventos que procesa un consumidor por segundo
```

Si llegan 9000 por segundo y un consumidor procesa 1000, necesitas 9 particiones y 9 consumidores.

### Repetidos

Por defecto, Kafka entrega cada evento **al menos una vez**. Hay dos fuentes de repetidos:

- El productor no recibió respuesta y envió otra vez.
- El consumidor procesó un evento y falló antes de confirmar el offset.

Tu consumidor tiene que estar listo para recibir repetidos. Guarda la clave de cada pago que ya procesó, no la del envío, y si el pago llega otra vez lo descarta.

### Hora del evento y hora de llegada

Un pago de las 10:01 puede llegar a las 10:06. Si quieres saber qué pasó a las 10:01, agrupa por la hora del pago, no por la hora en que llegó. También tienes que decidir cuánto tiempo esperas a los que llegan tarde. Lo que llega después de ese tiempo se guarda aparte.

Una ventana junta los eventos de un periodo, por ejemplo los de 15:00 a 15:10. El tiempo que esperas a los que llegan tarde se llama watermark. Si esperas 5 minutos, esa ventana se cierra a las 15:15.

### Brokers y réplicas

Kafka corre en varias máquinas, y cada una se llama broker. Cada partición tiene un broker principal, que es su líder. El factor de replicación dice cuántas copias hay de cada partición. Con 3 copias, si se apaga el líder, otro broker que tiene una copia toma su lugar. Con una sola copia, nadie puede leer esa partición hasta que la máquina vuelva.

### Batch o streaming

Para escoger, pregunta cuánto pierde el negocio si la respuesta llega más tarde. Si detectas un fraude mañana, el dinero ya se fue: ahí hace falta streaming. Un reporte semanal no mejora si los datos llegan cada segundo. El streaming cuesta más de mantener, así que úsalo solo cuando esperar cuesta dinero.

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

**1.** Un tópico de Kafka tiene 12 particiones. Lo lee un grupo de 12 consumidores que no alcanza a procesar todo: el lag, los eventos que faltan por leer, crece cada hora. Alguien quiere agregar 6 consumidores al grupo. ¿Va a servir?

- A) Sí, porque 18 consumidores procesan más que 12.
- B) No, porque hay que ponerlos en otro grupo para que lean la mitad de los eventos.
- C) Sí, si los 6 nuevos empiezan por los eventos más viejos.
- D) No, porque ya hay un consumidor por partición y los nuevos no tendrían qué leer.

<details><summary>Respuesta</summary>

**D.** En un grupo, cada partición la lee un solo consumidor. Lo que sirve es procesar más rápido cada evento o agregar particiones. Otro grupo recibiría otra vez todos los eventos, sin quitarle trabajo al primero.

</details>

**2.** Un banco publica los movimientos de todas las cuentas en un tópico con 8 particiones, sin clave. A veces el sistema procesa un retiro antes que el depósito que lo cubría, y lo rechaza. ¿Cómo haces que los movimientos de una cuenta se lean en orden, sin que el sistema procese más lento?

- A) Publicando con la hora del movimiento como clave.
- B) Publicando con el número de cuenta como clave.
- C) Leyendo las 8 particiones con un solo consumidor.
- D) Dejando el tópico con una sola partición.

<details><summary>Respuesta</summary>

**B.** Kafka conserva el orden dentro de cada partición, y los eventos con la misma clave van siempre a la misma. Con una sola partición también hay orden, pero solo puede trabajar un consumidor. Un consumidor que lee 8 particiones no sabe cuál evento ocurrió primero.

</details>

**3.** Un consumidor recibe un pago, lo guarda en la base y después confirma el offset. A veces se cae entre los dos pasos, y al volver recibe el mismo pago. ¿Cómo evitas que el pago se guarde dos veces?

- A) Confirmo el offset antes de guardar, para que Kafka no vuelva a enviar ese pago.
- B) Bajo la retención del tópico, para que el pago ya no esté cuando el consumidor vuelva.
- C) Uso el identificador del pago como clave en la base, para no agregar otra fila.
- D) Agrego un segundo consumidor al grupo, para que tome el pago mientras el primero vuelve.

<details><summary>Respuesta</summary>

**C.** Confirmar antes cambia el problema por uno peor: si se cae en medio, el pago se pierde. Se acepta que un evento llegue más de una vez y se hace que guardarlo dos veces dé el mismo resultado.

</details>

**4.** Los pagos de una tienda llegan a un tópico de Kafka. Fraude y Contabilidad necesitan leer todos los pagos. Los dos equipos configuraron sus consumidores con el mismo grupo, `pagos`. Contabilidad se queja de que le faltan la mitad. ¿Por qué?

- A) Porque dentro de un grupo cada pago lo lee un solo consumidor, y los dos equipos se los reparten.
- B) Porque Kafka borra cada pago cuando alguien lo lee, y Fraude lee más rápido.
- C) Porque el tópico tiene pocas particiones, y hace falta una para cada equipo.
- D) Porque Contabilidad confirma los offsets después de procesar, y pierde los pagos que llegan mientras tanto.

<details><summary>Respuesta</summary>

**A.** Un grupo reparte el trabajo entre sus consumidores. Si dos equipos necesitan todo, cada uno usa su propio grupo, con sus propios offsets, y ninguno retrasa al otro. Kafka no borra un evento porque alguien lo leyó: lo borra cuando se cumple el tiempo de retención.

</details>

**5.** Un sensor mide la temperatura de un camión refrigerado cada minuto. El camión pasa por una zona sin señal y a las 15:20 envía la medición de las 15:02. Las ventanas son de 10 minutos y el sistema espera 15 minutos a los datos atrasados antes de cerrar cada una. ¿Qué pasa con esa medición?

- A) Entra en la ventana de 15:20 a 15:30, porque es la que está abierta cuando llega.
- B) Se descarta, porque la ventana de 15:00 a 15:10 se cerró a las 15:10.
- C) Entra en la ventana de 15:00 a 15:10, que se cierra a las 15:25.
- D) Se descarta, porque llegó 18 minutos después y el sistema espera 15.

<details><summary>Respuesta</summary>

**C.** La ventana se decide con la hora de la medición, no con la de llegada. El sistema espera 15 minutos desde que termina la ventana, es decir, hasta las 15:25. Si hubiera llegado a las 15:30, haría falta otra regla: guardarla aparte o corregir el resultado.

</details>

**6.** Una cadena de tiendas revisa el inventario cada mañana a las 7:00 para hacer el pedido a sus proveedores. Alguien propone usar Kafka para tener el inventario actualizado cada segundo. ¿Qué recomiendas?

- A) Kafka: con datos al segundo, el pedido de las 7:00 sería más exacto que con los de la noche.
- B) Un proceso cada hora: es un punto medio entre los datos de la noche y los datos al segundo.
- C) Kafka: un proceso nocturno puede fallar, y con eventos la información nunca se pierde.
- D) Un proceso cada noche: la decisión se toma una vez al día y así hay menos que operar.

<details><summary>Respuesta</summary>

**D.** A las 7:00, el inventario de la noche es el mismo que el del último segundo si las tiendas están cerradas. La frecuencia depende de cuándo se decide. Cambiaría si las tiendas pudieran pedir varias veces al día.

</details>

## Entrega

Los ejercicios 2 y 3 y la salida de cada script en el mensaje del pull request. Apaga Redpanda con `docker compose down -v`: borra también los eventos guardados.
