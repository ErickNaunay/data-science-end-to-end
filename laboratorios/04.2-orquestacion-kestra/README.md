# 04.2 Orquestación con Kestra

> Objetivo: convertir un script que se corre a mano en un flujo programado, con reintentos, cargas que se pueden repetir y recuperación de fechas perdidas.

**Lectura previa:** ["Functional Data Engineering: a modern paradigm for batch data processing"](https://maximebeauchemin.medium.com/functional-data-engineering-a-modern-paradigm-for-batch-data-processing-2327ec32c42a), Maxime Beauchemin, creador de Airflow y Superset.

**Referencia:** [Horarios y backfill en Kestra](https://kestra.io/docs/workflow-components/triggers/schedule-trigger).

## Contexto

Un `cron` corre un comando a una hora. Si el comando falla, no lo intenta otra vez ni te avisa. Un orquestador sí puede hacerlo. Estas son sus piezas:

| Pieza | Para qué |
|---|---|
| Flow | Las tareas y su orden, en un archivo YAML |
| Ejecución | Una corrida del flow, con el estado y los logs de cada tarea |
| Retry | Repite una tarea que falló |
| Schedule | Lanza el flow según un horario |
| Backfill | Lanza las ejecuciones que no ocurrieron, cada una con su fecha |

El orquestador dice qué corre y cuándo. Los datos los procesan la base, Spark o tu contenedor.

### Qué errores se reintentan

| Error | Qué significa | Qué hacer |
|---|---|---|
| 429 | Demasiadas consultas | Reintentar con más espera |
| 503 o timeout | El servicio no está disponible | Reintentar, con un límite |
| 401 o 403 | La clave no sirve o no tiene permiso | Fallar de inmediato y avisar |
| 400 | La consulta está mal escrita | Corregir el código |

Con espera creciente, el orquestador espera más tiempo antes de cada intento nuevo. Si la fuente está saturada y le preguntas cada segundo, la saturas más. Si ningún intento funciona, la ejecución tiene que quedar como fallida.

### Fecha lógica

Cada ejecución procesa la fecha que le corresponde, no la del día en que corre. Si hoy recuperas el 14 de septiembre, el script tiene que recibir `2026-09-14`. En Kestra es `trigger.date`.

### Idempotencia

Una carga es idempotente si la corres dos veces y el resultado es el mismo que si la corres una. Lo necesitas porque los reintentos y los backfills cargan otra vez los mismos datos. La forma más simple es borrar los datos de esa fecha y volver a insertarlos, en la misma transacción.

### Terminar sin error no es terminar bien

`SUCCESS` significa que ninguna tarea dio error. Los datos pueden estar incompletos o equivocados. Por eso la última tarea del flow los revisa.

### Orden de las tareas

En un flujo, cada tarea dice qué otras tienen que terminar antes. A ese dibujo de tareas y flechas se le llama DAG. Si dos tareas no dependen una de la otra, pueden correr al mismo tiempo, y el flujo solo tiene que esperar a la más lenta.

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

**1.** Una tarea descarga precios de una API todas las noches. Anoche recibió un error 401, que significa que la clave no es válida. La tarea tiene configurados 10 reintentos con espera creciente. ¿Qué va a pasar?

- A) Va a fallar una sola vez, porque el orquestador reconoce el 401 y cancela los demás intentos.
- B) Va a funcionar en alguno de los intentos, porque la espera le da tiempo a la API para recuperarse.
- C) Va a fallar en los 10 intentos y el equipo se va a enterar más tarde, porque la clave sigue siendo inválida.
- D) Va a fallar en los 10 intentos y la API va a bloquear la cuenta, así que conviene usar un solo reintento.

<details><summary>Respuesta</summary>

**C.** Reintentar sirve para errores que se arreglan solos, como un servicio caído. Una clave vencida necesita que alguien la cambie. Conviene que la tarea falle al primer 401 y avise.

</details>

**2.** Un flujo diario estuvo apagado del 3 al 5 de mayo. El 8 de mayo, alguien lo ejecuta tres veces a mano para recuperar los tres días. El script pide los datos de `hoy`. ¿Qué queda en la tabla?

- A) Los datos del 3, el 4 y el 5 de mayo, uno por cada ejecución.
- B) Los datos del 8 de mayo, y los tres días siguen perdidos.
- C) Los datos del 3 al 8 de mayo, porque la API entrega todo lo que está pendiente.
- D) Los datos del 5, el 6 y el 7 de mayo, que son los tres días anteriores.

<details><summary>Respuesta</summary>

**B.** El script pide la fecha en que corre, no la que se perdió. Hace falta un backfill de esos tres días y un script que use la fecha lógica de cada ejecución. Si la carga agrega filas, el 8 de mayo además queda triplicado.

</details>

**3.** Un flujo carga las ventas de cada día. Lo lanzas para 30 días pasados y falla en el día 18. Corriges el error y lo lanzas otra vez para los 30 días. ¿Cómo tiene que cargar los datos para que los días 1 a 17 no queden repetidos?

- A) Las ejecuciones corren en orden, para que el día 18 encuentre los anteriores.
- B) Cada ejecución reintenta varias veces, para no fallar otra vez en el día 18.
- C) Cada ejecución agrega los datos de su fecha al final de la tabla.
- D) Cada ejecución borra los datos de su fecha y los escribe de nuevo.

<details><summary>Respuesta</summary>

**D.** Los días 1 a 17 se van a cargar dos veces. Si cada carga reemplaza su fecha, la segunda vez deja lo mismo que la primera. A eso se le llama idempotencia.

</details>

**4.** Un flujo tiene cinco tareas. `ventas` tarda 20 minutos, `clientes` tarda 15 y ninguna depende de la otra. `unir` necesita las dos y tarda 10. Después corren `validar`, 5 minutos, y `publicar`, 5 minutos. ¿Cuánto tarda el flujo si `ventas` y `clientes` corren en paralelo?

- A) 40 minutos, porque `unir` tiene que esperar a la más lenta de las dos.
- B) 35 minutos, porque `unir` puede empezar cuando termina la primera de las dos.
- C) 55 minutos, porque el tiempo total es la suma de las cinco tareas.
- D) 37.5 minutos, porque dos tareas en paralelo tardan el promedio de las dos.

<details><summary>Respuesta</summary>

**A.** 20 + 10 + 5 + 5 = 40. El tiempo lo decide el camino más largo. Acelerar `clientes` no cambia nada, porque de todos modos hay que esperar a `ventas`.

</details>

**5.** Un equipo usa `cron` para correr `extraer.py && cargar.py && reporte.py` cada noche. Anoche falló `cargar.py` y el reporte no salió. Alguien propone pasar a un orquestador. ¿Qué podría hacer el equipo que hoy no puede?

- A) Que las tres tareas terminen más rápido, porque el orquestador las corre en paralelo.
- B) Evitar que `reporte.py` corra cuando la carga falla, porque con `cron` habría corrido igual.
- C) Ver qué tarea falló y cuántas veces, repetir solo esa parte y ejecutar fechas anteriores.
- D) Que el flujo no vuelva a fallar, porque el orquestador corrige los errores de cada tarea.

<details><summary>Respuesta</summary>

**C.** El `&&` ya detiene la cadena cuando algo falla. Lo que falta es historial, reintentos y una forma de recuperar un día. Las tres tareas dependen una de otra, así que no pueden correr en paralelo.

</details>

**6.** El flujo de anoche terminó en `SUCCESS`. La tabla de ventas tiene 5000 filas y un día normal tiene entre 9500 y 10 500. ¿Qué habría avisado del problema?

- A) Un reintento de la tarea de carga, para que vuelva a pedir los datos que no llegaron.
- B) Una tarea que compare las filas cargadas con las de los días anteriores y falle si faltan muchas.
- C) Un segundo horario, para que una ejecución posterior complete las filas que faltan.
- D) Una alerta que avise cuando el flujo termine en `FAILED`, porque hoy nadie recibe ese aviso.

<details><summary>Respuesta</summary>

**B.** El orquestador sabe si el programa terminó, no si los datos están completos. Como no hubo error, no habría alerta ni reintento. La regla sobre la cantidad de filas la tiene que escribir el equipo.

</details>

## Entrega

Los ejercicios 2 y 3: los archivos `.yml` y `.py` que cambiaste y la salida de cada `comprobar.py` en el mensaje del pull request. Al terminar, apaga los servicios con `docker compose down`.
