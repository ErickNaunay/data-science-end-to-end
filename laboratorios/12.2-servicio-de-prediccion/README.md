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

Sin contrato, alguien puede mandar una distancia de −3 km. El modelo responde un número igual, y nadie se entera del error.

### Mismas features que en el entrenamiento

La app manda la fecha y las zonas. El servicio calcula la hora, si es fin de semana y si hay tarifa fija, con la misma función que usaste al entrenar. Si las calcula de otra forma, el modelo recibe datos distintos y se equivoca, pero no da ningún error. En inglés se llama training-serving skew.

### Respaldo

El servicio carga el modelo una sola vez, cuando arranca. Si el archivo no está o está dañado, no se cae: responde con la fórmula anterior y lo dice en el campo `origen`. También lo dice en `/salud`, para que te enteres antes de que alguien reclame.

### Registro

Guarda cada predicción con un identificador, la fecha, los datos que llegaron, la respuesta y la versión del modelo. Cuando sepas la tarifa real, la unes con ese identificador. Si no lo guardas, no puedes medir si el modelo acierta.

### Contenedor

La imagen tiene el código, el modelo y las librerías con su versión. Dentro del contenedor, uvicorn tiene que usar `0.0.0.0`. Con `127.0.0.1` solo acepta peticiones que salen del mismo contenedor, y las tuyas no entran.

### Pruebas del servicio

`TestClient` llama a tu servicio sin levantarlo. Muchas veces se usa con un modelo falso, que responde siempre lo mismo, para revisar rápido que la entrada se valide y que la respuesta tenga la forma correcta. Eso no dice nada del modelo real. Para eso se necesita otra prueba, que cargue el modelo que vas a publicar y revise que sus respuestas tengan sentido.

### Réplicas

Una réplica es una copia del servicio. Si tienes varias, un balanceador reparte las peticiones entre ellas. La latencia es cuánto tarda una petición y el throughput, cuántas se atienden por segundo. Con más réplicas atiendes más peticiones a la vez y nadie hace fila, pero cada predicción tarda lo mismo.

```
réplicas = peticiones por segundo / peticiones que atiende una réplica, redondeado hacia arriba
```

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

**1.** Un servicio que estima el tiempo de espera de una cita recibe `edad: "treinta"` y responde 500. El equipo que llama al servicio cree que está caído y abre un reclamo. ¿Cómo lo arreglas?

- A) Respondo 200 con un mensaje de error en el cuerpo, para que nadie piense que el servicio está caído.
- B) Convierto a número las edades escritas con palabras, para que el servicio acepte cualquier formato.
- C) Declaro en el contrato que la edad es un entero, para que el servicio responda 422.
- D) Reemplazo la edad por la mediana cuando llegue texto, para que el servicio siempre responda.

<details><summary>Respuesta</summary>

**C.** Un código 5xx dice que falló el servicio y un 4xx dice que la petición está mal. El 422 le muestra a quien llama qué corregir. Si usas la mediana sin avisar, la persona recibe una estimación que no es la suya.

</details>

**2.** El archivo del modelo llegó dañado en el último despliegue. El servicio estima tarifas, y también tiene la fórmula que se usaba antes del modelo. ¿Qué debería hacer el servicio?

- A) No arrancar, para que nadie reciba una tarifa que no viene del modelo.
- B) Arrancar y responder con la fórmula, sin avisar, porque la persona recibe una tarifa razonable.
- C) Arrancar y responder 0 en cada petición, para que quien llama note que algo está mal.
- D) Arrancar, responder con la fórmula e informar en `/salud` que el modelo no está activo.

<details><summary>Respuesta</summary>

**D.** La persona obtiene una tarifa y el equipo se entera del problema. Si no se avisa, el servicio puede pasar semanas sin el modelo. Un 0 puede terminar cobrado. No arrancar es razonable cuando no existe un respaldo seguro.

</details>

**3.** Un modelo de tarifas se equivoca 1.2 dólares en la prueba y 4.5 en producción, desde el primer día. Al entrenar, la hora estaba en horario local. El servicio la calcula en UTC, cinco horas más tarde. ¿Cómo lo arreglas?

- A) Quito la hora, porque es un dato que no se conoce al predecir.
- B) Uso la misma función para calcular la hora al entrenar y en el servicio.
- C) Simplifico el modelo, porque se aprendió de memoria los datos de la prueba.
- D) Entreno otra vez con los viajes del primer mes en producción.

<details><summary>Respuesta</summary>

**B.** Cuando son las 6 de la tarde, el servicio le dice al modelo que son las 11 de la noche. El modelo está bien: recibe un dato equivocado. Entrenar otra vez tapa el problema hasta que alguien vuelva a calcular la hora de otra forma.

</details>

**4.** Cada réplica de un servicio responde en 80 milisegundos y atiende 50 peticiones por segundo. En la hora de más uso llegan 380 por segundo y las respuestas empiezan a tardar segundos. ¿Cómo lo arreglas?

- A) Con una sola réplica que tenga más memoria, para que quepan las peticiones.
- B) Con 8 réplicas o más. Cada respuesta baja a unos 10 milisegundos.
- C) Con un modelo más rápido. Agregar réplicas no cambia lo que se espera.
- D) Con 8 réplicas o más. Cada respuesta vuelve a tardar unos 80 milisegundos.

<details><summary>Respuesta</summary>

**D.** 380 / 50 = 7.6, así que hacen falta 8, y conviene alguna más por si falla una. Las réplicas aumentan cuántas peticiones se atienden a la vez. Quitan la espera en la fila, pero no hacen más rápida la predicción.

</details>

**5.** Las pruebas de tu servicio usan un modelo falso que siempre responde 10. Comprueban que el servicio rechace los datos inválidos y que la respuesta tenga el formato correcto. Todas pasan. En producción, el modelo real responde 500 dólares para todos los viajes. ¿Por qué las pruebas no lo vieron?

- A) Porque revisan el servicio, y en ellas nunca se usa el modelo real.
- B) Porque les faltan más ejemplos de datos inválidos.
- C) Porque se corrieron antes de publicar el servicio y no después.
- D) Porque 500 tiene un formato distinto al que esperaba la prueba.

<details><summary>Respuesta</summary>

**A.** Con un modelo falso compruebas que el servicio recibe, valida y responde bien. No dice nada sobre lo que calcula el modelo real. Para eso hace falta otra prueba, que cargue el modelo que vas a publicar y revise que un viaje corto cueste menos que uno largo. Y en producción, el monitoreo.

</details>

**6.** Tu servicio lleva un mes estimando tarifas y quieres medir su error. En la tabla de predicciones guardaste la tarifa estimada y la hora. En la tabla de viajes está la tarifa real. ¿Por qué no puedes medirlo bien?

- A) Porque no hay un identificador que una cada estimación con su viaje.
- B) Porque un mes no alcanza para medir el error de un modelo que trabaja todo el año.
- C) Porque hay que guardar el MAE de cada predicción en el momento en que se responde.
- D) Porque hay que reentrenar con ese mes antes de comparar lo estimado con lo real.

<details><summary>Respuesta</summary>

**A.** El servicio genera un identificador al predecir, lo devuelve y viaja con la reserva hasta que se conoce la tarifa real. Si unes por la hora, mezclas estimaciones con viajes de otras personas, y el error que sale no es el del modelo.

</details>

## Entrega

Las carpetas `ejercicio2/` y `ejercicio3/` con tu código, y una captura de `python comprobar.py` con los cinco pasos del ejercicio 3. No subas los archivos `.joblib` ni `.jsonl`.
