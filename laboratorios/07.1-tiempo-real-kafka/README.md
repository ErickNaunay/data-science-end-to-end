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

**1.** Un tópico tiene 12 particiones. Un grupo tiene 12 consumidores activos y su lag crece. ¿Qué lo reduce?

- A) Agregar 6 consumidores más al mismo grupo.
- B) Hacer más rápido el proceso de cada evento o agregar particiones.
- C) Crear otro grupo que lea el mismo tópico.
- D) Bajar cada cuánto confirma los offsets cada consumidor.

<details><summary>Respuesta</summary>

**B.** Ya hay un consumidor por partición. Los que agregues no reciben ninguna. Otro grupo leería todo por su cuenta, sin ayudar al primero.

</details>

**2.** Inventario y Facturación necesitan leer todas las ventas. Los dos usan el mismo `group_id`. ¿Qué pasa?

- A) Los dos reciben todas las ventas, en el mismo orden.
- B) El segundo en conectarse recibe un error de Kafka.
- C) Cada uno recibe solo una parte de las ventas.
- D) Facturación recibe las ventas que Inventario ya confirmó.

<details><summary>Respuesta</summary>

**C.** Kafka reparte las particiones entre los miembros de un grupo. Para que cada área reciba todo, cada una necesita su propio grupo.

</details>

**3.** Los eventos de una misma cuenta deben procesarse en orden. El tópico tiene 8 particiones. ¿Qué haces?

- A) Publicar con el número de cuenta como clave.
- B) Usar un solo consumidor para las 8 particiones.
- C) Agregar la hora de envío y ordenar en la base de datos.
- D) Bajar el tópico a una sola partición.

<details><summary>Respuesta</summary>

**A.** La clave lleva todos los eventos de una cuenta a la misma partición, y ahí el orden se respeta. Una sola partición también ordena, pero solo admite un consumidor.

</details>

**4.** Un consumidor confirma el offset apenas recibe el evento y después lo guarda en la base. Se cae entre los dos pasos. ¿Qué pasa con ese evento?

- A) Se procesa otra vez cuando el consumidor vuelve a arrancar.
- B) Se pierde, porque el grupo ya lo marcó como leído.
- C) Kafka lo envía a otro consumidor del mismo grupo.
- D) Queda en el lag hasta que alguien lo confirme a mano.

<details><summary>Respuesta</summary>

**B.** Al arrancar, el grupo sigue desde el offset confirmado. Por eso se confirma después de guardar, y se acepta que algún evento llegue dos veces.

</details>

**5.** Un sensor sin señal envía a las 15:20 una medición de las 15:02. Quieres saber qué temperatura había a las 15:02. ¿Qué haces?

- A) Registrarla a las 15:20, que es cuando el sistema la conoció.
- B) Descartarla, porque la ventana de las 15:00 ya se cerró.
- C) Guardarla con la hora promedio entre las dos.
- D) Usar su hora de medición y definir qué pasa con lo que llega tarde.

<details><summary>Respuesta</summary>

**D.** Si el resultado de las 15:00 ya se publicó, la política dice si se corrige o si queda en un registro aparte.

</details>

**6.** Una cadena de tiendas revisa el inventario cada mañana para pedir a sus proveedores. Alguien propone Kafka. ¿Qué respondes?

- A) No conviene, porque la decisión se toma una vez al día.
- B) Conviene, porque los pedidos se basarían en datos más recientes.
- C) Conviene, porque el batch no permite recuperar un día perdido.
- D) No conviene, porque Kafka no puede guardar datos de inventario.

<details><summary>Respuesta</summary>

**A.** Un proceso nocturno llega a tiempo y es más simple de operar. Cambiaría si las tiendas pudieran pedir varias veces al día.

</details>

## Entrega

Los ejercicios 2 y 3 y la salida de cada script en el mensaje del pull request. Apaga Redpanda con `docker compose down -v`: borra también los eventos guardados.
