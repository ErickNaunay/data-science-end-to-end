# 12.2 Servicio de predicción: contrato, contenedor y respaldo

> Objetivo: poner un modelo detrás de una API que rechace datos inválidos, responda aunque el modelo falle y registre cada predicción.

**Lectura previa:** ["Continuous Delivery for Machine Learning"](https://martinfowler.com/articles/cd4ml.html), Sato, Wider y Windheuser, Thoughtworks. Lee "Model Serving" y "Testing and Quality in Machine Learning".

**Referencia:** [Request Body (FastAPI)](https://fastapi.tiangolo.com/tutorial/body/).

## Contexto

### Contrato

El contrato dice qué datos recibe el servicio, de qué tipo y en qué rango. FastAPI lo revisa con Pydantic antes de llegar al modelo. Un rango se declara con `Field(gt=0, le=200)` y una lista cerrada de valores con `Literal["app", "tarjeta"]`.

| Código | Significado | Quién lo corrige |
|---|---|---|
| 200 | Hay respuesta | |
| 422 | Los datos no cumplen el contrato | Quien llama |
| 500 | El servicio falló | El equipo del servicio |

Sin contrato, una distancia de −3 km llega al modelo y el modelo responde un número. Nadie se entera.

### Mismas features que en el entrenamiento

La app manda la fecha y las zonas. El servicio calcula la hora, el fin de semana y la tarifa fija con la misma función del entrenamiento. Si las calcula de otra forma, el modelo se equivoca sin dar error. Se llama diferencia entre entrenamiento y servicio (training-serving skew).

### Respaldo

El modelo se carga una vez, al arrancar. Si el archivo falta o está dañado, el servicio no se cae: responde con la fórmula anterior y lo dice en el campo `origen`. `/salud` también lo dice, así la alerta llega antes que el reclamo.

### Registro

Cada predicción se guarda con un identificador, la fecha, la entrada, la respuesta y la versión del modelo. Cuando llega la tarifa real, se unen por el identificador. Sin eso no hay monitoreo.

### Contenedor

La imagen lleva el código, las librerías con versión fija y el modelo. Dentro del contenedor, uvicorn tiene que escuchar en `0.0.0.0`: con `127.0.0.1` solo se escucha a sí mismo.

### Réplicas

Una réplica es una copia del servicio, y un balanceador reparte las peticiones entre ellas. La latencia es cuánto tarda una petición. El throughput es cuántas se atienden por segundo. Más réplicas suben el throughput y quitan la espera en la fila. No hacen más rápida la predicción.

## Ejercicio 1: servicio de tarifas

**Carpeta:** [`ejercicio1/`](./starter/ejercicio1/).

1. Entrena el modelo y levanta el servicio:

   ```
   cd laboratorios/12.2-servicio-de-prediccion/starter/ejercicio1
   python entrenar.py
   uvicorn servicio:app --port 8000
   ```

   Abre `http://localhost:8000/docs`. En el Codespace, el enlace está en la pestaña **Ports**.

2. Limita la distancia en el contrato (`TODO 1`) y manda un viaje con distancia negativa. `metodo_pago` ya es una lista cerrada con `Literal`: manda también un viaje pagado con `"cheque"`.
3. Programa el respaldo (`TODO 2`) y arranca con `RUTA_MODELO=no_existe.joblib` para probarlo.
4. Predice con las features del entrenamiento (`TODO 3`).
5. Registra cada predicción (`TODO 4`) y revisa `predicciones.jsonl`.
6. Corre `pytest -v`.
7. Corrige el `Dockerfile` (`TODO 5`) y levanta el contenedor:

   ```
   docker build -t servicio-tarifa .
   docker run --rm -p 8000:8000 servicio-tarifa
   ```

## Ejercicio 2: contrato y error 422

**Carpeta:** [`ejercicio2/`](./starter/ejercicio2/). El servicio decide si un pago va a revisión.

1. Declara todos los campos del pago.
2. Agrega los rangos y los valores permitidos.
3. Calcula la probabilidad de fraude.
4. Decide si se revisa, con el umbral de 0.10.
5. Escribe dos pruebas en `test_servicio_fraude.py`.

```
python entrenar_fraude.py
python comprobar.py
```

## Ejercicio 3: respaldo, registro y contenedor

**Carpeta:** [`ejercicio3/`](./starter/ejercicio3/). `servicio_alquiler.py` ya predice. Falta que resista en producción.

1. Haz que arranque aunque el modelo no cargue.
2. Dilo en `/salud`.
3. Responde con 7 dólares por metro cuadrado cuando no hay modelo.
4. Registra cada predicción.
5. Escribe el `Dockerfile` y levanta el contenedor.

Si el servicio del ejercicio 1 sigue corriendo, detenlo antes: los dos usan el puerto 8000.

```
python entrenar_alquiler.py
docker build -t servicio-alquiler .
docker run --rm -d -p 8000:8000 --name alquiler servicio-alquiler
python comprobar.py
```

Al terminar, detén el contenedor con `docker stop alquiler`. Si responde `No such container`, ya se había detenido solo: pasa mientras el `Dockerfile` no levante uvicorn.

## Preguntas

**1.** Un servicio que estima el tiempo de espera de una cita recibe `edad: "treinta"` y responde 500. El equipo que llama al servicio cree que está caído y abre un reclamo. ¿Qué cambio resuelve el problema?

- A) Declarar en el contrato que la edad es un entero, para que el servicio responda 422.
- B) Responder 200 con un mensaje de error en el cuerpo, para que nadie piense que el servicio está caído.
- C) Reemplazar la edad por la mediana cuando llegue texto, para que el servicio siempre responda.
- D) Convertir a número las edades escritas con palabras, para que el servicio acepte cualquier formato.

<details><summary>Respuesta</summary>

**A.** Un código 5xx dice que falló el servicio y un 4xx dice que la petición está mal. El 422 le muestra a quien llama qué corregir. Usar la mediana sin avisar entrega una estimación para otra persona.

</details>

**2.** El archivo del modelo llegó dañado en el último despliegue. El servicio estima tarifas y tiene escrita la regla que se usaba antes del modelo. ¿Qué comportamiento conviene programar?

- A) Arrancar y responder 0 en cada petición, para que quien llama note que algo está mal.
- B) No arrancar, para que nadie reciba una tarifa que no viene del modelo.
- C) Arrancar, responder con la regla e informar en `/salud` que el modelo no está activo.
- D) Arrancar y responder con la regla, sin avisar, porque la persona recibe una tarifa razonable.

<details><summary>Respuesta</summary>

**C.** La persona obtiene una tarifa y el equipo se entera del problema. Si no se avisa, el servicio puede pasar semanas sin el modelo. Un 0 puede terminar cobrado. No arrancar es razonable cuando no existe un respaldo seguro.

</details>

**3.** Un modelo de tarifas tiene un MAE de 1.2 dólares en la prueba y de 4.5 en producción, desde el primer día. El entrenamiento calculó la hora en horario local. El servicio la calcula en UTC, cinco horas más tarde. ¿Cuál es la causa y cómo se corrige?

- A) El modelo memorizó la prueba. Se regulariza y se mide otra vez con datos nuevos.
- B) La hora es información del futuro. Se quita de las columnas del modelo.
- C) Los viajes cambiaron desde el entrenamiento. Se reentrena el modelo con los datos del primer mes.
- D) La hora se calcula distinto en los dos lados. Se usa la misma función en ambos.

<details><summary>Respuesta</summary>

**D.** El modelo recibe las 6 de la tarde como si fueran las 11 de la noche. No cambió el mundo ni falta regularizar: cambió el dato. Reentrenar lo escondería hasta que alguien vuelva a usar las dos versiones de la función.

</details>

**4.** Cada réplica de un servicio responde en 80 milisegundos y atiende 50 peticiones por segundo. En la hora de más uso llegan 380 por segundo y las respuestas empiezan a tardar segundos. ¿Qué se necesita?

- A) Al menos 8 réplicas detrás de un balanceador. Cada respuesta va a tardar cerca de 10 milisegundos.
- B) Un modelo más rápido, porque agregar réplicas reparte las peticiones y no cambia lo que esperan.
- C) Al menos 8 réplicas detrás de un balanceador. Cada respuesta va a tardar cerca de 80 milisegundos.
- D) Una réplica con más memoria, porque las peticiones se acumulan cuando no caben en la máquina.

<details><summary>Respuesta</summary>

**C.** 380 / 50 = 7.6, así que hacen falta 8, y conviene alguna más por si falla una. Las réplicas aumentan cuántas peticiones se atienden a la vez. Quitan la espera en la fila, pero no hacen más rápida la predicción.

</details>

**5.** Un servicio tarda 900 milisegundos en responder. Al medir cada paso, leer el modelo del disco toma 890 y predecir toma 4. El modelo se lee en cada petición. ¿Qué cambias?

- A) Agrego réplicas, para que la lectura del disco se reparta entre varias máquinas.
- B) Leo el modelo una sola vez, cuando el servicio arranca, y lo dejo en memoria.
- C) Paso a predicciones por lotes, para que ninguna persona espere la lectura.
- D) Entreno un modelo más simple, para que la predicción tarde 1 milisegundo.

<details><summary>Respuesta</summary>

**B.** Medir antes de cambiar muestra dónde está el tiempo. Un modelo más simple ahorra 3 milisegundos de 900. Con más réplicas, cada persona sigue esperando 900.

</details>

**6.** Tu servicio lleva un mes estimando tarifas y quieres medir su error. En la tabla de predicciones guardaste la tarifa estimada y la hora. En la tabla de viajes está la tarifa real. ¿Por qué no puedes medirlo bien?

- A) Porque no hay un identificador que una cada estimación con su viaje.
- B) Porque un mes no alcanza para medir el error de un modelo que trabaja todo el año.
- C) Porque hay que guardar el MAE de cada predicción en el momento en que se responde.
- D) Porque hay que reentrenar con ese mes antes de comparar lo estimado con lo real.

<details><summary>Respuesta</summary>

**A.** El servicio genera un identificador al predecir, lo devuelve y viaja con la reserva hasta que se conoce la tarifa real. Unir por la hora cruza estimaciones con viajes ajenos, y el error que sale no es el del modelo.

</details>

## Entrega

Las carpetas `ejercicio2/` y `ejercicio3/` con tu código, y una captura de `python comprobar.py` con los cinco pasos del ejercicio 3. No subas los archivos `.joblib` ni `.jsonl`.
