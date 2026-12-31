# 04.2 Orquestación con Kestra

> Objetivo: convertir un script que se corre a mano en un flujo programado, con reintentos, cargas que se pueden repetir y recuperación de fechas perdidas.

**Lectura previa:** ["Functional Data Engineering: a modern paradigm for batch data processing"](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a), Maxime Beauchemin, creador de Airflow y Superset.

**Referencia:** [Horarios y backfill en Kestra](https://kestra.io/docs/workflow-components/triggers/schedule-trigger).

## Contexto

Un `cron` corre un comando a una hora. No sabe si el paso anterior terminó bien, no reintenta y no deja ver qué pasó. Un orquestador agrega eso:

| Pieza | Para qué |
|---|---|
| Flow | Las tareas y su orden, en un archivo YAML |
| Ejecución | Una corrida del flow, con el estado y los logs de cada tarea |
| Retry | Repite una tarea que falló |
| Schedule | Lanza el flow según un horario |
| Backfill | Lanza las ejecuciones que no ocurrieron, cada una con su fecha |

El orquestador coordina. El trabajo pesado lo hacen la base, Spark o tu contenedor.

### Qué errores se reintentan

| Error | Qué significa | Qué hacer |
|---|---|---|
| 429 | Demasiadas consultas | Reintentar con más espera |
| 503 o timeout | El servicio no está disponible | Reintentar, con un límite |
| 401 o 403 | La clave no sirve o no tiene permiso | Fallar de inmediato y avisar |
| 400 | La consulta está mal escrita | Corregir el código |

Con espera creciente, cada intento aguarda más que el anterior. Si la fuente está saturada, repetir cada segundo empeora el problema. Cuando se agotan los intentos, la ejecución debe quedar como fallida.

### Fecha lógica

Cada ejecución procesa la fecha que le corresponde, no la del día en que corre. Si hoy recuperas el 14 de septiembre, el script tiene que recibir `2026-09-14`. En Kestra es `trigger.date`.

### Idempotencia

Una carga es idempotente si correrla dos veces deja el mismo resultado que correrla una. Hace falta porque los reintentos y los backfills repiten trabajo. La forma más simple es borrar la fecha y volver a insertarla, en la misma transacción.

### Lo que no detecta

`SUCCESS` dice que las tareas terminaron sin error. No dice que los datos estén bien. Por eso el flow termina con una validación.

## Preparación

Usa una máquina de 4 núcleos en el Codespace ("Change machine type"). Desde `starter/`:

```
docker compose up -d
docker build -t ingesta-lab:v1 imagen/
```

Kestra tarda unos 30 segundos y queda en el puerto 8080. Entra con `admin@kestra.io` y `Admin1234`.

## Ejercicio 1: carga diaria de ventas

**Carpeta:** [`starter/ejercicio1/`](./starter/ejercicio1/). El flow comprueba el acceso, carga las ventas en una base y las valida.

```
cd ejercicio1
bash ../subir_a_kestra.sh flow_ventas.yml ingesta_ventas.py fuente.py
```

En Kestra, abre `curso.ventas` → `ventas_diarias` y presiona **Execute** varias veces.

1. La mitad falla con un 503 y las tareas que siguen no corren. Agrega el reintento con espera creciente (`TODO 1`).
2. Pasa la fecha de la ejecución al script (`TODO 2`).
3. Ejecuta dos veces el mismo día. La validación falla, porque las filas están repetidas. Corrige la carga (`TODO 3`).
4. Programa el flow a las 6 de la mañana (`TODO 4`).
5. Recupera tres días pasados con un backfill, desde la pestaña **Triggers**. Mira en los logs qué fecha recibió cada uno.
6. Consulta la tabla:

```
docker compose -f ../docker-compose.yml exec almacen psql -U almacen -c "SELECT fecha, count(*) FROM ventas GROUP BY fecha ORDER BY fecha"
```

Cada vez que cambies un archivo, vuelve a subirlo.

## Ejercicio 2: dependencias y reintentos

**Carpeta:** [`starter/ejercicio2/`](./starter/ejercicio2/). Una estación de clima responde 429 seis de cada diez veces.

1. Dale nombre y namespace al flow (`TODO 1`).
2. Agrega la tarea que comprueba el acceso y decide si lleva reintento (`TODO 2`).
3. Agrega un reintento exponencial a la tarea que registra (`TODO 3`).
4. Agrega la tarea del resumen, que solo corre si el registro terminó bien (`TODO 4`).
5. Sube el flow y ejecútalo hasta tener tres ejecuciones correctas. Abre una con más de un intento y mira cuánto esperó entre cada uno.

Comprueba con `python3 comprobar.py`.

## Ejercicio 3: horario, backfill y cargas repetibles

**Carpeta:** [`starter/ejercicio3/`](./starter/ejercicio3/). Una bodega cuenta su inventario cada lunes. El orquestador estuvo apagado y faltan tres lunes.

1. Corrige la carga para que se pueda repetir (`TODO 1`). Súbela y ejecuta el flow dos veces: el 2026-01-01 queda con tres filas, aunque antes lo hayas corrido sin corregir.
2. Pasa la fecha de la ejecución al script (`TODO 2`).
3. Programa el flow los lunes a las 7 de la mañana (`TODO 3`).
4. Recupera los tres últimos lunes con un backfill.
5. Repite uno de esos lunes con **Replay**, no con un **Execute** nuevo. La tabla no debe tener filas de más.

Comprueba con `python3 comprobar.py`.

## Preguntas

**1.** Una tarea descarga precios de una API. Recibe un 401 y tiene un retry de 10 intentos con espera creciente. ¿Qué va a pasar?

- A) El décimo intento funciona, porque la espera da tiempo a que la API se recupere.
- B) Falla igual, media hora más tarde, porque la clave sigue siendo inválida.
- C) Kestra detecta que es un 401 y cancela los intentos que faltan.
- D) La API entrega una clave nueva después de varios intentos seguidos.

<details><summary>Respuesta</summary>

**B.** El retry sirve para errores que se arreglan solos. Una credencial inválida necesita que alguien la cambie, y conviene enterarse en el primer minuto.

</details>

**2.** Un flow diario estuvo apagado del 3 al 5 de mayo. El 8 de mayo alguien lo corre tres veces con **Execute**. El script usa la fecha actual. ¿Qué queda en la tabla?

- A) Los datos del 3, 4 y 5 de mayo, uno por cada ejecución.
- B) Los datos del 5 de mayo, que fue el último día perdido.
- C) El 8 de mayo, una o tres veces, y los tres días siguen perdidos.
- D) Nada, porque Kestra no permite ejecutar un día que ya pasó.

<details><summary>Respuesta</summary>

**C.** Cada ejecución procesa la fecha que recibe. Hace falta un backfill con ese rango y un script que lea la fecha lógica.

</details>

**3.** Un backfill de 30 días falla en el día 18. Lo lanzas otra vez completo. ¿Qué necesita la carga para que eso sea seguro?

- A) Reemplazar los datos de cada fecha, en lugar de agregarlos.
- B) Tener un retry de al menos 30 intentos en cada tarea.
- C) Correr a una hora distinta de la ejecución programada.
- D) Guardar los logs de los primeros 17 días en otra tabla.

<details><summary>Respuesta</summary>

**A.** Los días 1 a 17 se van a cargar dos veces. Si la carga agrega filas, esos días quedan duplicados.

</details>

**4.** Un equipo tiene un `cron` que corre `a.py && b.py && c.py`. Anoche falló `b.py`. ¿Qué no puede hacer sin escribir más código?

- A) Evitar que `c.py` corra cuando `b.py` termina con un error.
- B) Retomar desde `b.py` para esa fecha y ver cuántos intentos hizo.
- C) Correr los tres scripts en el orden en que están escritos.
- D) Lanzar los tres scripts todos los días a la misma hora.

<details><summary>Respuesta</summary>

**B.** `&&` ya detiene la cadena. Lo que falta es el historial, los reintentos y poder repetir una sola parte para una fecha.

</details>

**5.** El flow terminó en `SUCCESS` y la tabla tiene la mitad de las filas de siempre. ¿Qué agregas?

- A) Un retry más largo en la tarea que carga la tabla.
- B) Una alerta cuando el flow termine en estado `FAILED`.
- C) Un segundo horario, para que el flow corra dos veces al día.
- D) Una tarea que compare las filas con las de días anteriores y falle.

<details><summary>Respuesta</summary>

**D.** El orquestador solo ve si el programa terminó bien. La cantidad esperada de filas la tienes que comprobar tú.

</details>

**6.** Una API limita a 60 consultas por minuto. Diez tareas reciben 429 a la vez y todas esperan exactamente 5 segundos. ¿Qué mejora la situación?

- A) Aumentar la espera en cada intento y variarla entre tareas.
- B) Bajar la espera a 1 segundo para terminar antes del límite.
- C) Quitar el retry, porque un 429 es un error del código.
- D) Subir a 50 el número máximo de intentos de cada tarea.

<details><summary>Respuesta</summary>

**A.** Si todas vuelven en el mismo segundo, chocan otra vez. La espera creciente baja la carga, y un tiempo distinto en cada tarea evita que coincidan.

</details>

## Entrega

Los ejercicios 2 y 3: los archivos `.yml` y `.py` que cambiaste y la salida de cada `comprobar.py` en el mensaje del pull request. Al terminar, apaga los servicios con `docker compose down`.
