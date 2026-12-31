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

**1.** Un servicio de citas médicas recibe `edad: "treinta"` y responde 500. ¿Qué falta?

- A) Declarar la edad como entero en el contrato, para que responda 422.
- B) Un modelo entrenado con edades escritas en texto.
- C) Un servidor con más memoria para la conversión.
- D) Cambiar la edad por la mediana cuando llega texto.

<details><summary>Respuesta</summary>

**A.** Con un 500 parece que falló el servicio. El 422 le dice a quien llama qué campo está mal.

</details>

**2.** El archivo del modelo se dañó en el despliegue. ¿Qué debería pasar con el servicio?

- A) No arrancar, para que alguien note el problema.
- B) Arrancar, responder con la regla anterior y decirlo en `/salud`.
- C) Arrancar y responder 0 en todas las peticiones.
- D) Arrancar y entrenar un modelo nuevo con la primera petición.

<details><summary>Respuesta</summary>

**B.** El usuario recibe una respuesta razonable y el equipo recibe la alerta. Responder 0 sin avisar es la peor opción: parece una respuesta válida.

</details>

**3.** El modelo tiene un MAE de 1.2 en la prueba y de 4.5 en producción desde el primer día. El servicio calcula la hora en UTC y el entrenamiento usó la hora local. ¿Cómo se llama el problema?

- A) Deriva de los datos, porque los viajes cambiaron.
- B) Sobreajuste, porque el modelo memorizó la prueba.
- C) Fuga de datos, porque la hora es información del futuro.
- D) Diferencia entre entrenamiento y servicio, porque la feature no es la misma.

<details><summary>Respuesta</summary>

**D.** La deriva llega con el tiempo. Un error alto desde el primer día apunta a cómo se calculan las columnas.

</details>

**4.** `docker run -p 8000:8000 mi-servicio` arranca sin errores y el navegador no recibe respuesta. Uvicorn dice que escucha en `127.0.0.1:8000`. ¿Qué cambias?

- A) El host de uvicorn a `0.0.0.0`, para que acepte conexiones de afuera.
- B) El puerto de la máquina, porque el 8000 está ocupado.
- C) La imagen base, porque le falta un navegador.
- D) Nada, porque hay que esperar a que cargue el modelo.

<details><summary>Respuesta</summary>

**A.** `127.0.0.1` dentro del contenedor es el propio contenedor. La petición viene de afuera.

</details>

**5.** Un servicio carga el modelo desde el disco en cada petición. La respuesta tarda 900 ms y predecir toma 4 ms. ¿Qué haces?

- A) Usar un modelo más simple para que prediga en 1 ms.
- B) Agregar réplicas hasta que baje el tiempo de cada petición.
- C) Cargarlo una sola vez al arrancar y dejarlo en memoria.
- D) Pasar a predicción por lotes para no cargarlo nunca.

<details><summary>Respuesta</summary>

**C.** El tiempo está en leer el archivo. Con más réplicas cada petición sigue tardando 900 ms.

</details>

**6.** El servicio lleva un mes en producción y quieres medir su error. Solo guardaste la tarifa estimada y la hora. ¿Qué problema tienes?

- A) Que falta el MAE de cada predicción en el momento de hacerla.
- B) Que un mes de datos no alcanza para medir el error.
- C) Que hay que volver a entrenar antes de medirlo.
- D) Que no puedes unir cada estimación con el viaje que ocurrió.

<details><summary>Respuesta</summary>

**D.** Dos viajes pueden pedirse a la misma hora. El identificador se genera al predecir y viaja con la reserva hasta que se conoce la tarifa real.

</details>

## Entrega

Las carpetas `ejercicio2/` y `ejercicio3/` con tu código, y una captura de `python comprobar.py` con los cinco pasos del ejercicio 3. No subas los archivos `.joblib` ni `.jsonl`.
