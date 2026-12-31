# 12.1 Patrones de despliegue: predicción por lotes o en línea

> Objetivo: elegir entre predicción por lotes y en línea, montar un proceso por lotes que se pueda repetir y probarlo en cada cambio.

**Lectura previa:** ["Real-time machine learning: challenges and solutions"](https://huyenchip.com/2022/01/02/real-time-machine-learning-challenges-and-solutions.html), Chip Huyen, 2022. Lee "Towards Online Prediction".

**Referencias:**

- [The ML Test Score (Google)](https://research.google/pubs/the-ml-test-score-a-rubric-for-ml-production-readiness-and-technical-debt-reduction/)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 7: Model Deployment and Prediction Service

## Contexto

### Por lotes o en línea

| | Por lotes | En línea |
|---|---|---|
| Cuándo se predice | A una hora fija, todo junto | Cuando llega cada petición |
| Quién espera | Nadie: se lee de una tabla | El usuario, unos milisegundos |
| Datos que usa | Los que había al correr el lote | Los de ese momento |
| Si falla | Se vuelve a correr antes de usarlo | El usuario lo nota en el acto |
| Costo | Bajo: la máquina se enciende y se apaga | Un servicio encendido todo el tiempo |

Para escoger, casi siempre alcanza con dos preguntas. ¿Sabes de antemano para quién vas a predecir? ¿La predicción sigue sirviendo si la calculaste hace unas horas? Si las dos respuestas son sí, usa lotes, que es más simple y más barato.

### Proceso por lotes

- **Idempotencia:** si corres dos veces el mismo lote, el resultado es el mismo. No se duplican filas.
- **Linaje:** cada predicción guarda qué modelo la calculó y en qué lote. Si alguien reclama por una tarifa, sabes de dónde salió.
- **Resumen:** cuántas filas entraron, cuántas salieron y cuántas pasan el umbral. Si hoy pasa el 40% y ayer pasó el 9%, no se usa el lote hasta saber por qué.

### Pruebas

| Tipo | Qué revisa | Ejemplo |
|---|---|---|
| Código | La forma de la salida | Una fila por viaje, en el mismo orden |
| Linaje | De dónde salió cada fila | Todas llevan la versión del modelo |
| Comportamiento | Que el modelo responda con sentido | Diez kilómetros más cuestan más |
| Disponibilidad | Que cada columna exista al predecir | Falla si alguien agrega la propina, que se conoce al final |

El error promedio no muestra si el modelo se comporta mal en algunos casos. Un modelo con buen MAE puede cobrar menos por un viaje más largo.

### Integración continua

En cada `push`, GitHub Actions crea una máquina limpia, instala las librerías y corre las pruebas. Si alguna falla, el commit queda marcado en rojo y el cambio no debería entrar a la rama principal. Así sabes que el código funciona también fuera de tu máquina.

### Publicar un modelo nuevo

| Estrategia | Qué pasa | Riesgo |
|---|---|---|
| Shadow | El nuevo recibe los casos reales y nadie usa su respuesta | Ninguno para el usuario |
| Canary | El nuevo atiende a una parte pequeña, como el 5% | Limitado a esa parte |
| Blue-green | Hay dos versiones listas y se cambia de una a otra | Todos reciben el cambio, y se vuelve rápido |
| Prueba A/B | Se reparte a los usuarios al azar y se compara el resultado del negocio | Una parte recibe la peor opción mientras dura |

## Ejercicio 1: tarifas de los viajes programados

**Carpeta:** [`ejercicio1/`](./starter/ejercicio1/).

1. Entrena y guarda el modelo, y corre el lote:

   ```
   cd laboratorios/12.1-batch-u-online/starter/ejercicio1
   python entrenar.py
   python predecir_lote.py
   ```

2. En `predecir_lote.py`, estima con el modelo (`TODO 1`) y agrega el linaje (`TODO 2`).
3. Corre el lote dos veces. Corrige la escritura para que no se dupliquen las filas (`TODO 3`).
4. En `test_predecir_lote.py`, escribe las dos pruebas de comportamiento (`TODO 4` y `TODO 5`) y córrelas con `pytest -v`.
5. Copia `pruebas-tarifas.yml` en `.github/workflows/` de tu fork, haz push y revisa la pestaña **Actions**.

## Ejercicio 2: cola de revisión de fraude

**Carpeta:** [`ejercicio2/`](./starter/ejercicio2/). Todo el código va en `puntuar_pagos.py`.

1. Calcula la probabilidad de fraude de los pagos de ayer.
2. Agrega el linaje.
3. Arma la cola con los pagos que pasan el umbral.
4. Guarda sin duplicar.
5. Escribe el resumen del lote.

```
python entrenar_fraude.py
python puntuar_pagos.py
python comprobar.py
```

## Ejercicio 3: pruebas e integración continua

**Carpeta:** [`ejercicio3/`](./starter/ejercicio3/). `costo_envios.py` funciona bien. Escribe las pruebas que avisen si alguien lo daña.

1. Una prueba del orden y del número de filas.
2. Una prueba del linaje.
3. Una prueba de comportamiento con el peso.
4. Una prueba de comportamiento con el tipo de envío.
5. El workflow de GitHub Actions, en `pruebas-envios.yml`.

`python comprobar.py` daña el código de cuatro formas y revisa que tus pruebas lo detecten.

## Preguntas

**1.** Una aseguradora calcula una vez al mes la probabilidad de que cada cliente cancele. Durante la semana siguiente, un equipo llama a los de mayor riesgo. Alguien propone un servicio en línea, para tener la probabilidad siempre actualizada. ¿Vale la pena?

- A) Sí, porque el operador necesita la probabilidad exacta en el momento de llamar.
- B) No, pero hay que calcularla cada hora, que es más barato que un servicio en línea.
- C) Sí, porque un cliente puede cancelar cualquier día.
- D) No. Con calcularla una vez al mes alcanza, porque las llamadas se hacen días después.

<details><summary>Respuesta</summary>

**D.** Nadie está esperando la respuesta, y una probabilidad de hace tres días lleva a la misma llamada. Un servicio encendido todo el mes cuesta más y hay que vigilarlo.

</details>

**2.** Un modelo decide si acepta un pago mientras el cliente espera. Usa tres datos: el monto, el comercio y cuántos pagos hizo esa tarjeta en los últimos 90 días. ¿Qué parte se puede calcular la noche anterior?

- A) Nada, porque todos los datos tienen que ser de este momento.
- B) Los pagos de los últimos 90 días de cada tarjeta.
- C) El monto y el comercio, que casi siempre son los mismos.
- D) La predicción completa de cada tarjeta.

<details><summary>Respuesta</summary>

**B.** Nadie sabe el monto ni el comercio hasta que el cliente paga, así que la predicción se hace en ese momento. Contar 90 días de pagos tarda, y casi no cambia desde anoche. Esa cuenta se deja lista.

</details>

**3.** Un modelo estima cuánto va a demorar un envío antes de que salga de la bodega. Un compañero agrega la columna `hora_de_entrega`. El error baja a la mitad y todas las pruebas automáticas pasan. ¿Qué prueba falta?

- A) Una que falle si el error del modelo sube frente a la versión anterior.
- B) Una que falle si la demora estimada es negativa.
- C) Una que falle si el servicio tarda más de un segundo en responder.
- D) Una que falle si el modelo usa una columna que todavía no existe al predecir.

<details><summary>Respuesta</summary>

**D.** La hora de entrega se conoce al final, así que contiene la respuesta. En la bodega esa columna va a estar vacía. La prueba compara las columnas del modelo con la lista de las que se conocen antes de salir. Las otras tres pasan: el error bajó, la demora es positiva y el servicio responde.

</details>

**4.** Un modelo que estima precios de casas tiene el menor error del equipo. Pero alguien prueba la misma casa con un cuarto más, y el precio baja 8000 dólares. ¿Qué prueba habría encontrado este problema antes de publicarlo?

- A) Una que revise que el modelo cargue y responda.
- B) Una que revise que el precio siempre sea mayor que cero.
- C) Una que agregue un cuarto a una casa y falle si el precio baja.
- D) Una que compare el error del modelo con el de la línea base.

<details><summary>Respuesta</summary>

**C.** El error es un promedio, y puede ser bajo aunque el modelo se comporte mal en algunos casos. Esa prueba revisa algo que en el negocio siempre se cumple. Se llama prueba de comportamiento.

</details>

**5.** Un banco quiere cambiar su modelo de fraude. El nuevo fue mejor con datos del pasado, pero nadie lo ha probado con pagos de hoy. Si se equivoca, le bloquea la tarjeta a un cliente. ¿Qué haces primero?

- A) Cambio todo de una vez en la madrugada, con el actual listo para volver.
- B) Le mando los pagos al nuevo también, pero sigue decidiendo el actual.
- C) Le paso al nuevo el 5% de los clientes, y vuelvo al actual si alguien reclama.
- D) Le paso al nuevo la mitad de los clientes durante un mes, y comparo.

<details><summary>Respuesta</summary>

**B.** Eso se llama shadow: guardas lo que el nuevo habría decidido, y ningún cliente sufre sus errores. El segundo paso puede ser un canary con el 5%. Medir si cambia el resultado del negocio necesita una prueba A/B, y conviene hacerla cuando ya se sabe que el modelo funciona.

</details>

**6.** Un cliente reclama por una tarifa que recibió hace tres semanas. Desde entonces el modelo cambió dos veces. ¿Qué tenías que haber guardado para poder explicársela?

- A) Las tres versiones del modelo, para estimar otra vez el viaje con cada una y ver cuál coincide.
- B) El MAE de cada versión, para saber qué tan confiable era la que estaba activa ese día.
- C) Con cada predicción, los datos que recibió el modelo, la versión que respondió y la fecha.
- D) La fecha en que se publicó cada versión, para deducir cuál estaba activa cuando se calculó.

<details><summary>Respuesta</summary>

**C.** Con esos tres datos se repite el cálculo exacto. La fecha de publicación no alcanza si hubo un canary o si una réplica no se reinició: ese día podían responder dos versiones.

</details>

## Entrega

Las carpetas `ejercicio2/` y `ejercicio3/` con tu código, los dos workflows en `.github/workflows/` y una captura de **Actions** en verde. Los archivos `.joblib` no se suben. Hoy vence el [PSet 3](../../psets/pset-03/README.md) y se asigna el [PSet 4](../../psets/pset-04/README.md).
