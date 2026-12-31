# 07.2 Laboratorio Integrador I

> Objetivo: dejar corriendo una cadena de datos de principio a fin, desde la fuente hasta una OBT, detectar una falla y recuperar las fechas perdidas.

No hay lectura nueva. Ten a mano los laboratorios de las clases 03.2 a 07.1.

## Contexto

La cadena es la misma del PSet 2, con datos comunes y DuckDB en lugar de Snowflake:

```
fuente → extraer.py → lago/ → cargar.py → raw → dbt (Bronze, Silver, Gold) → obt.py → salida/obt
```

| Etapa | Qué puede fallar | Cómo se controla | Clase |
|---|---|---|---|
| Extraer | La fuente responde 503 | Reintentos con espera creciente | 04.2 |
| Lake | Alguien transforma antes de guardar | Se guarda como llegó | 05.2 |
| Cargar | La fecha se carga dos veces | Se reemplaza la fecha completa | 04.2 |
| Cargar | La fuente cambia sin avisar | Contrato de datos | 05.1 |
| dbt | Un join multiplica filas | Grano, `unique` y `relationships` | 06.1 |
| OBT | Se pierden o repiten observaciones | Comparar filas y claves antes de guardar | 06.2 |

`pipeline.py` corre las etapas en orden, para las fechas que le digas. Hace en tu terminal lo mismo que un flow de Kestra: si falla la red, intenta otra vez, y si una etapa falla, se detiene. Para que corra sola cada noche, la pones en una imagen (03.2) y la llamas desde un flow que le pasa la fecha (04.2).

## Ejercicio 1: ventas de una tienda

**Carpeta:** [`starter/tienda/`](./starter/tienda/). La cadena está armada y se detiene en las pruebas de dbt.

```
cd laboratorios/07.2-integrador-datos/starter/tienda
python3 pipeline.py 2026-05-01 2026-05-02 2026-05-03
```

1. Corre la cadena dos veces con las mismas fechas y cuenta las filas de `raw.ventas`. Corrige la carga (`TODO 1`, en `cargar.py`).
2. Lee qué pruebas fallaron. Quita los reenvíos (`TODO 2`, en `int_ventas.sql`).
3. Deja un cliente por fila (`TODO 3`, en `dim_cliente.sql`).
4. Corre la cadena completa y compara las filas de `fct_ventas` y de la OBT.
5. Cambia el promedio del contrato para que una fecha no cumpla. Mira dónde se detiene y qué quedó en la base. Vuelve al valor original y corre esa fecha otra vez.

## Ejercicio 2: de la fuente a Gold

**Carpeta:** [`starter/bicicletas/`](./starter/bicicletas/). Viajes de un sistema de bicicletas públicas. Usa las fechas del 1 al 3 de mayo de 2026.

1. Guarda en el lake los viajes de cada fecha, sin transformar (`TODO 1`, en `extraer.py`).
2. Carga cada fecha de forma que se pueda repetir (`TODO 2`, en `cargar.py`).
3. Escribe el modelo Bronze (`TODO 3`).
4. Escribe el modelo Silver, sin reenvíos y con la duración en minutos (`TODO 4`).
5. Construye la dimensión, los hechos y sus pruebas (`TODO 5`).

Corre `python3 pipeline.py 2026-05-01 2026-05-02 2026-05-03` dos veces y comprueba con `python3 comprobar.py 2`.

## Ejercicio 3: OBT, falla y recuperación

En la misma carpeta, a partir de lo que dejaste en el ejercicio 2.

6. Agrega el contrato en `cargar.py` (`TODO 6`). Corre el 4 de mayo. La cadena se debe detener antes de tocar la base.
7. Construye la OBT con el barrio de origen y de destino (`TODO 7`, en `obt.py`).
8. El proveedor publicó la versión corregida del 4 de mayo. Recupera esa fecha con `python3 pipeline.py --version 2 2026-05-04` y después corre el 5 y el 6.
9. Comprueba que el 4 de mayo tiene duraciones razonables y que ninguna fecha está repetida.

Comprueba con `python3 comprobar.py 3`.

## Caso de práctica

Este caso es para prepararte para el examen. Junta las clases 01.1 a 07.1. Las respuestas no están en el repositorio: resuélvelo primero por tu cuenta y después lo revisamos en clase.

Quipu Envíos es una empresa inventada. Sus cifras también.

### La empresa

Quipu Envíos entrega 40 000 paquetes al día en 14 ciudades de Ecuador y Perú. En el 9% de las entregas no hay nadie en casa, y el repartidor tiene que volver otro día. Cada segunda visita cuesta 3.50 dólares.

La empresa quiere saber qué entregas van a fallar para avisarle al cliente a tiempo. Un mensaje de WhatsApp cuesta 0.05 dólares.

### Los modelos

El equipo probó tres. El KS mide qué tan bien separa cada uno las entregas que fallan de las que no. Va de 0 a 1, y más alto es mejor.

| Modelo | Cuándo responde | Qué datos usa | KS |
|---|---|---|---|
| De la mañana | A las 5:00, antes de cargar los camiones | Dirección e historial del cliente | 0.38 |
| En ruta | Mientras el camión avanza, antes de cada entrega | Lo anterior, el GPS y los mensajes que llegaron hasta ese momento | 0.46 |
| De cierre | A las 22:00 | Todos los mensajes del día | 0.55 |

### Los datos

- **Pedidos.** Están en una base PostgreSQL que se llama `pedidos-db`.
- **Eventos.** La app de cada repartidor publica lo que pasa en el tópico `eventos_ruta` de Kafka, que tiene 18 particiones. Lo leen Operaciones y Atención al Cliente.
- **Mensajes.** Son archivos JSON con textos, audios y fotos. Su forma cambia seguido, crecen 2 TB al mes y todavía no se sabe para qué otros modelos van a servir.
- **Direcciones.** Una API externa devuelve la ubicación de cada dirección.

Finanzas consulta todas las semanas el costo de las segundas visitas, por ciudad y por mes.

### El proceso de la noche

Un flow de Kestra corre todos los días a la 1:00. Extrae, carga, revisa los datos, corre dbt y al final un job de Spark. El job tiene 240 particiones y cada una tarda 40 segundos en un núcleo. Cada worker tiene 8 núcleos.

El proceso corre en un contenedor. En desarrollo se levanta con Docker Compose, junto con `pedidos-db`. En producción, la infraestructura se crea con Terraform.

### Lo que salió mal en junio

1. El 5% de las entregas no tiene mensajes. Casi siempre son de clientes molestos que bloquearon a la empresa. Ninguna otra columna dice que estaban molestos.
2. La oficina de Lima empezó a enviar la hora local en lugar de UTC. Son cinco horas de diferencia.
3. El equipo de la app quiere cambiar la columna `motivo` de número a texto. La usan 11 procesos.
4. La API de direcciones respondió 503 una noche y 401 otra.

## Preguntas

**1.** ¿Cuál de estos planes dice qué predecir y también cómo saber si sirvió?

- A) Predecir qué entregas van a fallar. Sortear a quién se le escribe entre las de mayor riesgo, y comparar.
- B) Predecir qué entregas van a fallar. Escribir a todas las de mayor riesgo y contar cuántas fallan a fin de mes.
- C) Predecir qué clientes contestan los mensajes. Escribirles a ellos y contar cuántos contestan cada semana.
- D) Predecir cuánto demora cada entrega. Ordenar las rutas y medir cuántos kilómetros se ahorran en un mes.

**2.** El mensaje sirve solo si llega antes de que el repartidor toque la puerta. ¿Qué modelo usas para avisar?

- A) El modelo de cierre, porque tiene el KS más alto.
- B) El modelo en ruta, porque es el mejor de los que responden a tiempo.
- C) El de la mañana, porque es el que responde primero.
- D) Los tres, y aviso cuando los tres estén de acuerdo en que va a fallar.

**3.** Un informe dice: "El modelo en ruta nos ahorra 90 000 dólares al mes". Esa cifra es lo que costaron las segundas visitas que el modelo habría marcado a tiempo. ¿Qué corriges?

- A) Que está incompleta, porque hay que sumarle las segundas visitas que el modelo no marcó.
- B) Que hay que multiplicarla por 0.46, que es el KS del modelo.
- C) Nada, porque el modelo sí habría marcado esas entregas.
- D) Que es lo máximo que se podría ahorrar. Falta medir cuántas entregas se salvan.

**4.** El modelo en ruta tiene 60% de probabilidad de que se logre construir y 80% de que sirva al negocio si funciona. Vale 90 000 dólares. El de la mañana tiene 90% y 60%, y vale 70 000. Los dos cuestan lo mismo. ¿Cuál construyes primero?

- A) El de la mañana, porque su probabilidad de éxito es de 54% y la del otro, de 48%.
- B) El de la mañana, porque es más seguro que se logre construir.
- C) El modelo en ruta, porque su valor esperado es de 43 200 dólares y el otro llega a 37 800.
- D) El modelo en ruta, porque vale 90 000 dólares, y las probabilidades no cambian cuál vale más.

**5.** El contenedor corre cada noche con `docker run --rm` y deja un reporte en `/app/salida`. En la mañana, el reporte no está. ¿Cómo lo conservas?

- A) Con `COPY salida/ salida/` en el Dockerfile, para que el reporte esté en la imagen.
- B) Con un volumen o una carpeta del servidor montada en `/app/salida`.
- C) Con un nombre fijo para el contenedor, para que Docker lo encuentre la noche siguiente.
- D) Con `EXPOSE` en el Dockerfile, para que el archivo salga del contenedor.

**6.** En producción, alguien borró a mano un servidor que creó Terraform. El código no cambió. Corres `terraform plan`. ¿Qué pasa?

- A) El plan lo crea en ese momento, porque el código es el que manda.
- B) El plan no muestra nada, porque el código no cambió.
- C) El plan lo quita del código, para que el archivo quede al día.
- D) El plan propone crearlo otra vez, y todavía no cambia nada.

**7.** La API de direcciones respondió 503 una noche y 401 otra. El 503 dice que el servicio no está disponible. El 401, que la clave no sirve. ¿Cómo configuras la tarea?

- A) Reintenta con espera creciente si es 503, y falla de inmediato con un aviso si es 401.
- B) Reintenta cinco veces con espera creciente en los dos casos.
- C) Reintenta sin límite si es 503, porque el servicio siempre vuelve.
- D) Usa las direcciones de ayer en los dos casos y termina en `SUCCESS`, para no detener el proceso.

**8.** La ejecución del 10 de junio falló después de sus tres reintentos. El horario sigue activo. ¿Qué pasa el 11 de junio a la 1:00?

- A) Corre primero la del 10 y, si termina bien, la del 11.
- B) Corre la del 11 y carga también los datos del 10.
- C) No corre nada, hasta que alguien marque el error como resuelto.
- D) Corre la del 11, y el 10 queda pendiente hasta que alguien lo ejecute otra vez.

**9.** El KS de 0.55 del modelo de cierre se midió solo con las entregas que sí tienen mensajes. ¿Qué piensas de ese número?

- A) Que es correcto, porque un 5% no alcanza para cambiarlo.
- B) Que con todas las entregas va a ser más alto, porque habrá más datos.
- C) Que puede ser más bajo, porque faltan los clientes más difíciles.
- D) Que se puede comparar con el del modelo de la mañana, que se midió con todas.

**10.** Para que lo de Lima y lo de `motivo` no se repita, los equipos van a escribir un contrato de datos para los eventos. ¿Cuál de estas opciones es un contrato?

- A) Un documento que explica las columnas de la app, para que cada equipo lo consulte cuando tenga una duda.
- B) Un acuerdo con versiones que dice qué columnas llegan, qué significan y en qué unidad, y que se revisa en cada carga.
- C) Una lista con el tipo de cada columna, que rechaza los eventos que llegan con un tipo distinto.
- D) Unas pruebas de dbt en cada equipo, que avisan después de la carga si algo no se parece a lo esperado.

**11.** `stg_entregas` tiene una fila por entrega. `fct_entregas` le agrega los mensajes, uniendo por cliente, y ahora el costo total sube 12%. ¿Qué haces?

- A) Dejo una sola fila de mensajes por entrega antes de unir.
- B) Pongo `SELECT DISTINCT` al final de `fct_entregas`.
- C) Quito la prueba `unique`, que ya se cumplió en `stg_entregas`.
- D) Divido el costo total para 1.12.

**12.** El historial de entregas ya no cabe en la memoria de una máquina. Alguien propone comprar una más grande y seguir con pandas, leyendo el archivo por partes. ¿Qué argumento es el más fuerte a favor de Spark?

- A) Que pandas no puede leer un archivo por partes, así que la propuesta no funciona.
- B) Que carga todo el historial en la memoria de cada máquina, y así nunca lee del disco.
- C) Que reparte las particiones entre varias máquinas, y si los datos crecen agregas otra.
- D) Que calcula cada paso apenas lo escribes, y así encuentra los errores antes.

**13.** El job tiene que terminar en 4 minutos. ¿Cuántos workers necesitas, como mínimo?

- A) 3
- B) 5
- C) 8
- D) 30

**14.** Un cliente escribe "no estoy en casa" a las 10:01. Por un problema de red, el mensaje llega a las 10:06, después de otros de las 10:04. Quieres saber qué pasaba a las 10:01. ¿Qué haces?

- A) Agrupo por la hora en que llegó, que es la que el sistema conoce con seguridad.
- B) Agrupo por la hora en que se escribió, y decido cuánto espero a los tardíos.
- C) Descarto los mensajes que llegan después de otros más recientes.
- D) Cambio su hora a las 10:06, para que los mensajes queden en orden.

**15.** ¿Qué diseño cubre lo que Quipu Envíos necesita?

- A) Kafka para avisar en ruta y un lake para los datos crudos. Cada noche, Kestra corre dbt y Spark y deja listas las tablas.
- B) Kafka para todo, también para el reporte de Finanzas. Así los datos están siempre al día y no hace falta un orquestador.
- C) Un proceso cada noche para todo, también para avisar en ruta. Es más simple y más barato de mantener.
- D) Todo en el warehouse, con los mensajes convertidos en columnas. Los archivos originales se borran para ahorrar espacio.

## Entrega

- `caso-practica.md`, con la letra que elegiste en cada una de las 15 preguntas y una línea que diga por qué.
- La carpeta `bicicletas/` con los siete `TODO` resueltos y la salida de `comprobar.py 2` y `comprobar.py 3` en el mensaje del pull request. Las carpetas `lago/` y `salida/` y el archivo `.duckdb` no se suben. Hoy vence el [PSet 2](../../psets/pset-02/README.md).
