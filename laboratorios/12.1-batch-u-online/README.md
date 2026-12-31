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

De las cuatro preguntas de la clase (cuánto puede esperar la decisión, si conoces los casos, si las features existen antes y qué pagas), dos suelen decidir: ¿conoces los casos con anticipación?, ¿la predicción pierde valor si tiene horas de vieja? Si los conoces y no pierde valor, usa lotes. Es más simple y más barato.

### Proceso por lotes

- **Idempotencia:** si corres dos veces el mismo lote, el resultado es el mismo. No se duplican filas.
- **Linaje:** cada predicción dice qué modelo la produjo y de qué lote es. Cuando alguien reclama una tarifa, sabes de dónde salió.
- **Resumen:** cuántas filas entraron, cuántas salieron y cuántas pasan el umbral. Si hoy pasa el 40% y ayer pasó el 9%, no se usa el lote hasta saber por qué.

### Pruebas

| Tipo | Qué revisa | Ejemplo |
|---|---|---|
| Código | La forma de la salida | Una fila por viaje, en el mismo orden |
| Linaje | De dónde salió cada fila | Todas llevan la versión del modelo |
| Comportamiento | Que el modelo responda con sentido | Diez kilómetros más cuestan más |

Una métrica promedio no ve un error de comportamiento. Un modelo con buen MAE puede cobrar menos por un viaje más largo en una zona.

### Integración continua

En cada `push`, GitHub Actions crea una máquina limpia, instala las librerías y corre las pruebas. Si alguna falla, el commit queda marcado y el cambio no entra a la rama principal. "En mi máquina funciona" deja de ser una respuesta.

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

**1.** Una aseguradora calcula cada mes la probabilidad de que un cliente cancele su póliza. Un equipo llama a los de mayor riesgo durante la semana siguiente. Alguien propone un servicio en línea para tener la probabilidad siempre actualizada. ¿Qué recomiendas?

- A) Un proceso por lotes una vez al mes: los clientes se conocen de antemano y la llamada ocurre días después.
- B) Un proceso por lotes cada hora: es más barato que el servicio y la probabilidad es casi actual.
- C) Un servicio en línea que se consulta en cada llamada: el operador ve la probabilidad de ese momento.
- D) Un servicio en línea: un cliente puede cancelar cualquier día, y la probabilidad del mes ya no sirve.

<details><summary>Respuesta</summary>

**A.** Nadie espera la respuesta y una probabilidad de hace unos días lleva a la misma llamada. Un servicio encendido todo el mes cuesta más y hay que vigilarlo. Calcular cada hora tampoco cambia a quién se llama.

</details>

**2.** Una pasarela de pagos decide si acepta un pago antes de que el cliente vea la confirmación. El modelo usa el monto, el comercio y cuántos pagos hizo esa tarjeta en los últimos 90 días. ¿Qué diseño conviene?

- A) Calcular todo en línea, incluida la cuenta de los pagos de 90 días, para que ningún dato sea de ayer.
- B) Calcular el historial de 90 días por lotes cada noche, y la predicción en línea con cada pago.
- C) Calcular la predicción por lotes cada noche para todas las tarjetas, y consultarla cuando llegue el pago.
- D) Calcular la predicción por lotes cada minuto, con los pagos que llegaron desde el lote anterior.

<details><summary>Respuesta</summary>

**B.** El monto y el comercio no se conocen hasta que alguien paga, así que la predicción tiene que ser en línea. Contar 90 días de pagos en ese momento agrega espera y casi no cambia desde anoche. Si hay que ver los pagos de la última hora, se agrega ese dato aparte.

</details>

**3.** El proceso nocturno guarda 1000 predicciones. Anoche falló cuando había escrito 500. Lo corres otra vez, termina bien y la tabla queda con 1500 filas. ¿Qué cambio corrige la causa?

- A) Que la consulta que lee la tabla quite las filas repetidas antes de usar las predicciones.
- B) Que el proceso continúe desde la fila 501, guardando hasta dónde llegó en cada corrida.
- C) Que el proceso tenga reintentos automáticos, para que nadie tenga que correrlo a mano.
- D) Que cada corrida borre las filas de su lote antes de escribir las nuevas.

<details><summary>Respuesta</summary>

**D.** Con reintentos, el proceso duplicaría filas sin que nadie lo vea. Quitar las repetidas al leer obliga a que todos lo recuerden. Continuar desde la fila 501 funciona hasta que el lote cambie de orden o de tamaño.

</details>

**4.** Un modelo de precios de casas tiene el mejor MAE del equipo. Alguien prueba la misma casa con un cuarto más y el precio estimado baja 8000 dólares. ¿Qué prueba habría detenido este modelo antes de publicarlo?

- A) Una que compruebe que el precio estimado sea siempre un número positivo.
- B) Una que compruebe que el modelo carga y responde con todas las columnas.
- C) Una que cambie solo el número de cuartos y falle si el precio baja.
- D) Una que compare el MAE con el de la línea base y falle si es mayor.

<details><summary>Respuesta</summary>

**C.** El MAE es un promedio y puede ser bajo aunque el modelo se comporte mal en algunos casos. La prueba de comportamiento revisa una regla que el negocio da por cierta. Conviene escribir varias: más área, más antigüedad, mejor zona.

</details>

**5.** Un banco quiere cambiar su modelo de fraude. El nuevo ganó con datos históricos, pero nadie lo ha visto con pagos reales. Un error del modelo bloquea la tarjeta de un cliente. ¿Cuál es el primer paso?

- A) Enviar al nuevo el 5% de los clientes, y volver al actual si alguno reclama.
- B) Cambiar todo de una vez en la madrugada, y tener listo el modelo actual para volver.
- C) Enviar al nuevo la mitad de los clientes durante un mes, y comparar cuántas tarjetas bloquea cada uno.
- D) Correr el nuevo en paralelo con pagos reales, y que siga decidiendo el actual.

<details><summary>Respuesta</summary>

**D.** Eso es un despliegue en shadow: el modelo ve casos reales y ningún cliente sufre sus errores. El segundo paso puede ser un canary con el 5%. Medir si cambia el resultado del negocio necesita una prueba A/B, y conviene hacerla cuando ya se sabe que el modelo funciona.

</details>

**6.** Un cliente reclama por una tarifa que recibió hace tres semanas. Desde entonces el modelo cambió dos veces. ¿Qué tenía que guardar el sistema para poder explicarla?

- A) La fecha en que se publicó cada versión, para deducir cuál estaba activa cuando se calculó.
- B) Con cada predicción, los datos que recibió el modelo, la versión que respondió y la fecha.
- C) El MAE de cada versión, para saber qué tan confiable era la que estaba activa ese día.
- D) Las tres versiones del modelo, para estimar otra vez el viaje con cada una y ver cuál coincide.

<details><summary>Respuesta</summary>

**B.** Con esos tres datos se repite el cálculo exacto. La fecha de publicación no alcanza si hubo un canary o si una réplica no se reinició: ese día podían responder dos versiones.

</details>

## Entrega

Las carpetas `ejercicio2/` y `ejercicio3/` con tu código, los dos workflows en `.github/workflows/` y una captura de **Actions** en verde. Los archivos `.joblib` no se suben. Hoy vence el [PSet 3](../../psets/pset-03/README.md) y se asigna el [PSet 4](../../psets/pset-04/README.md).
