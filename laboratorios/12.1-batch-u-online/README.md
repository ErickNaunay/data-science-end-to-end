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

**1.** Una aseguradora calcula cada mes la probabilidad de que un cliente cancele, para llamarlo la semana siguiente. ¿Qué patrón usas?

- A) En línea: así la probabilidad está siempre actualizada.
- B) Por lotes: los clientes se conocen y la llamada es días después.
- C) En línea: los clientes pueden cancelar en cualquier momento.
- D) Ninguno: hay que calcularla durante cada llamada.

<details><summary>Respuesta</summary>

**B.** Nadie espera la respuesta y una probabilidad de ayer sirve igual. Un servicio encendido todo el mes cuesta más y no aporta.

</details>

**2.** Una pasarela tiene que aceptar o rechazar un pago antes de que el cliente vea la confirmación. ¿Qué patrón usas?

- A) Por lotes, cada hora, porque es más barato.
- B) Por lotes, cada minuto, porque casi es en línea.
- C) En línea, porque el pago no existe hasta que el cliente lo hace.
- D) Por lotes la noche anterior, con todos los pagos posibles.

<details><summary>Respuesta</summary>

**C.** No puedes calcular antes algo que todavía no pasó, y la decisión se necesita en milisegundos.

</details>

**3.** El proceso de anoche falló a la mitad y lo vuelves a correr. La tabla queda con 1500 filas y el lote tenía 1000. ¿Qué faltó?

- A) Idempotencia: la segunda corrida agregó en lugar de reemplazar.
- B) Linaje, porque no se sabe qué modelo las produjo.
- C) Capacidad, porque la máquina se quedó sin memoria.
- D) Integración continua, porque nadie revisó el código.

<details><summary>Respuesta</summary>

**A.** Las 500 filas del primer intento quedaron. Al escribir hay que reemplazar las del mismo lote.

</details>

**4.** Un modelo de precios de casas tiene el mejor MAE del equipo. Para la misma casa, con un cuarto más, estima 8000 dólares menos. ¿Qué prueba lo detecta?

- A) La que cuenta las filas de la salida.
- B) La que cambia un solo dato y revisa hacia dónde se mueve la predicción.
- C) La que compara el MAE con el de la línea base.
- D) La que revisa la versión del modelo.

<details><summary>Respuesta</summary>

**B.** El promedio esconde estos casos. La prueba de comportamiento fija lo que siempre tiene que cumplirse.

</details>

**5.** Un compañero dice que las pruebas pasan en su máquina, y en GitHub Actions fallan. ¿Cuál es la causa más probable?

- A) GitHub Actions usa otra versión de las pruebas.
- B) Las pruebas de comportamiento no sirven en la nube.
- C) El workflow corre solo en la rama principal.
- D) Su máquina tiene un archivo o una librería que no está en el repositorio.

<details><summary>Respuesta</summary>

**D.** La máquina de Actions empieza vacía. Solo tiene lo que está en el repositorio y en `requirements.txt`.

</details>

**6.** Un cliente reclama por una tarifa de hace tres semanas. Desde entonces cambiaste el modelo dos veces. ¿Qué necesitas para responder?

- A) La versión del modelo y la fecha guardadas junto a esa predicción.
- B) El MAE del modelo actual y el de los dos anteriores.
- C) Volver a estimar el viaje con el modelo actual.
- D) El promedio de las tarifas de ese día en la misma ruta.

<details><summary>Respuesta</summary>

**A.** El modelo actual da otra tarifa. Con el linaje cargas la versión exacta que la calculó.

</details>

## Entrega

Las carpetas `ejercicio2/` y `ejercicio3/` con tu código, los dos workflows en `.github/workflows/` y una captura de **Actions** en verde. Los archivos `.joblib` no se suben. Hoy vence el [PSet 3](../../psets/pset-03/README.md) y se asigna el [PSet 4](../../psets/pset-04/README.md).
