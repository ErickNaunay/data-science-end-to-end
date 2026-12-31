# 06.1 Modelado analítico con dbt

> Objetivo: transformar datos crudos en un star schema por capas, con el grano definido y pruebas que detecten cuándo un join multiplica filas.

**Lectura previa:** ["Kimball's Dimensional Data Modeling"](https://www.holistics.io/books/setup-analytics/kimball-s-dimensional-data-modeling/), The Analytics Setup Guidebook, Holistics.

**Referencia:** [How we structure our dbt projects (dbt Labs)](https://docs.getdbt.com/best-practices/how-we-structure/1-guide-overview).

## Contexto

dbt corre transformaciones en SQL dentro del warehouse. Cada archivo `.sql` es un modelo y `ref()` dice de qué otro modelo depende. Con eso dbt sabe el orden y puede probar cada tabla.

| Capa | Qué hace | Qué no hace |
|---|---|---|
| Raw | Guarda los datos como llegaron | Nada se corrige aquí |
| Bronze (`stg_`) | Ordena nombres y tipos, una tabla por fuente | Ni joins ni reglas de negocio |
| Silver (`int_`) | Limpia, quita versiones viejas, une y define cálculos | No agrega para un reporte |
| Gold (`fct_`, `dim_`) | Star schema listo para consultar | No repite cálculos de Silver |

`source()` apunta a las tablas crudas y solo se usa en Bronze. De ahí en adelante, todo es `ref()`.

### Star schema

- **Hechos** (`fct_`): lo que ocurre y se mide. Tiene claves y medidas.
- **Dimensiones** (`dim_`): el contexto para agrupar. Cliente, producto, fecha.

El **grano** dice qué representa una fila: "una línea de pedido pagado". Escríbelo antes del SQL. Si no puedes decirlo en una frase, la tabla mezcla dos cosas.

### Joins que multiplican filas

Si un cliente tiene dos direcciones y unes por cliente, sus ventas aparecen dos veces y el total sube. No hay error. Hay dos formas de corregirlo:

- Elegir una fila por clave, como la dirección principal.
- Agregar antes de unir, como sumar los pagos por cita.

`DISTINCT` al final esconde el síntoma: si dos filas difieren en una columna, siguen siendo dos.

### Una sola definición

Si Finanzas y Ventas usan `monto_neto`, se calcula una vez en Silver y las dos lo leen con `ref()`. Calculado en cada reporte, tarde o temprano da distinto.

### Pruebas

| Prueba | Qué comprueba |
|---|---|
| `unique`, `not_null` | La clave identifica cada fila |
| `relationships` | Cada clave de los hechos existe en su dimensión |
| `accepted_values` | Solo hay valores conocidos |
| Prueba propia en `tests/` | Una regla de tu negocio. Falla si la consulta devuelve filas |

### Cómo se guarda un modelo

| Tipo | Qué guarda | Cuándo |
|---|---|---|
| Vista | Solo la consulta. Se calcula cada vez que alguien la lee | Datos pequeños, capa Bronze |
| Tabla | El resultado completo. Se reconstruye en cada corrida | Consultas frecuentes |
| Incremental | El resultado, y en cada corrida procesa solo lo reciente | Hechos con millones de filas |

Un modelo incremental necesita una clave única. Con ella, una venta corregida reemplaza a la anterior y no se agrega como otra fila.

### Cambios en una dimensión

Un cliente se muda o un vendedor cambia de ciudad. Hay dos formas de guardarlo:

- **Tipo 1:** se reemplaza el valor. Los reportes anteriores cambian con él.
- **Tipo 2:** se agrega una fila con fecha de inicio y de fin. Cada venta se une con la fila que estaba vigente ese día.

## Preparación

Cada ejercicio es un proyecto de dbt. Desde su carpeta:

```
python3 cargar_raw.py
dbt build
```

`dbt build` corre los modelos y las pruebas en orden. Si una prueba falla, no construye lo que depende de ella.

## Ejercicio 1: ventas de una tienda

**Carpeta:** [`starter/ejercicio1/`](./starter/ejercicio1/). Dos pruebas fallan: hay ventas y clientes repetidos.

1. Lee los pedidos con `source()` (`TODO 1`). Mira el grafo con `dbt ls --select +fct_ventas`.
2. Un pedido tiene una fila por cada cambio de estado. Quédate con la última (`TODO 2`).
3. Corrige `monto_neto`, que no descuenta el descuento (`TODO 3`).
4. Une solo con la dirección principal (`TODO 4`).
5. Agrega las pruebas `relationships` (`TODO 5`).
6. Corre `python3 consultar.py`. La suma por ciudad y categoría debe ser igual al total de `fct_ventas`.

## Ejercicio 2: Bronze y Silver

**Carpeta:** [`starter/ejercicio2/`](./starter/ejercicio2/). Citas y pagos de una clínica.

1. Escribe los modelos Bronze de citas y pagos con `source()`.
2. Quédate con la última versión de cada cita.
3. Une las citas con sus pagos. Debe quedar una fila por cita, también en las que no tienen pagos.
4. Agrega las cuatro pruebas de `pruebas.yml`.
5. Escribe una prueba propia: lo pagado en las citas es igual a lo que dice la tabla de pagos.

## Ejercicio 3: star schema en Gold

**Carpeta:** [`starter/ejercicio3/`](./starter/ejercicio3/). Préstamos de una biblioteca. Silver ya está listo.

1. Construye las tres dimensiones.
2. Define el grano y construye la tabla de hechos.
3. Agrega `unique` y `not_null` en cada clave.
4. Agrega `relationships` entre los hechos y las tres dimensiones.
5. Responde en `consulta.sql` cuánta multa se cobró por género de libro y tipo de socio.

Después de `dbt build`, comprueba los ejercicios 2 y 3 con `python3 comprobar.py`.

## Preguntas

**1.** `stg_envios` tiene una fila por envío y pasa la prueba `unique` en `envio_id`. Después, `fct_envios` une los envíos con las bodegas por ciudad, y la misma prueba falla. Alguien propone agregar `SELECT DISTINCT`. ¿Qué está pasando y qué conviene hacer?

- A) Hay ciudades con más de una bodega y cada una repite el envío. Hay que definir qué bodega le corresponde.
- B) La prueba ya se hizo en `stg_envios`. Hay que quitarla de `fct_envios` para no repetirla.
- C) Hay ciudades con más de una bodega y cada una repite el envío. El `DISTINCT` deja una fila por envío.
- D) La fuente mandó envíos repetidos. Hay que quitarlos en `stg_envios` antes de unirlos con las bodegas.

<details><summary>Respuesta</summary>

**A.** La clave era única antes del join, así que la fuente no es el problema. `DISTINCT` no quita esas filas, porque la bodega es distinta en cada una. Hay que decidir la regla, por ejemplo la bodega que despachó.

</details>

**2.** Ventas y Finanzas muestran un margen distinto para marzo. Cada equipo calcula la fórmula en su propio tablero: uno resta los envíos y el otro no. ¿Qué cambio evita que se repita?

- A) Mantener las dos fórmulas y poner nombres distintos a cada margen, para que nadie los confunda.
- B) Acordar la fórmula, escribirla en un modelo de Silver y que los dos tableros lo lean.
- C) Acordar la fórmula, escribirla en la documentación y que cada equipo la copie en su tablero.
- D) Calcular el margen en la tabla cruda, para que los dos tableros reciban el dato ya resuelto.

<details><summary>Respuesta</summary>

**B.** Con una sola definición, el próximo cambio llega a los dos. Si cada equipo la copia, uno la va a actualizar y el otro no. La tabla cruda conserva lo que envió la fuente, sin reglas del negocio.

</details>

**3.** Una tabla tiene una fila por cada producto de cada pedido: `pedido_id`, `producto_id`, `monto` y `costo_envio`. El costo de envío es del pedido completo y se repite en cada fila. Un reporte suma `costo_envio` y el total es el doble del real. ¿Cuál es la causa?

- A) Se suma un dato del pedido en una tabla que tiene una fila por producto.
- B) Faltan productos en la tabla, y por eso el costo se reparte entre menos filas.
- C) El reporte debe sumar por producto y no por pedido, porque así se cargó la tabla.
- D) Hay pedidos repetidos, y la prueba `unique` en `pedido_id` los habría encontrado.

<details><summary>Respuesta</summary>

**A.** El grano es un producto dentro de un pedido. Un pedido con tres productos cuenta su envío tres veces. `pedido_id` se repite a propósito, así que `unique` fallaría siempre. El costo de envío va en una tabla con una fila por pedido.

</details>

**4.** Una vendedora trabajó en Quito hasta mayo y desde junio trabaja en Guayaquil. La tabla `dim_vendedor` se actualiza y ahora dice solo "Guayaquil". El reporte de ventas de marzo por ciudad cambió sin que nadie tocara las ventas. ¿Qué diseño lo corrige?

- A) Guardar la ciudad actual y la anterior en dos columnas, y usar la anterior en los reportes viejos.
- B) Guardar una copia de `dim_vendedor` por cada venta, para que ninguna actualización la modifique.
- C) Guardar una fila por cada periodo de la vendedora, y unir cada venta con la que estaba vigente.
- D) Guardar solo la ciudad actual y volver a generar el reporte de marzo cada vez que alguien cambie de ciudad.

<details><summary>Respuesta</summary>

**C.** Es una dimensión de tipo 2: conserva la historia. Cada venta apunta a la versión que existía ese día. Con dos columnas alcanza para un cambio, y se pierde el dato cuando la vendedora cambia por segunda vez.

</details>

**5.** Una tabla de ventas tiene 800 millones de filas y se reconstruye completa cada noche en 3 horas. Cada día llegan 1 millón de ventas nuevas, y algunas ventas se corrigen hasta 3 días después. ¿Qué configuración conviene?

- A) Una vista, porque no guarda datos y siempre muestra las ventas con sus correcciones.
- B) Una tabla que se reconstruya completa una vez por semana, porque así tarda menos en total.
- C) Un modelo incremental que cada noche agregue solo las ventas del último día al final de la tabla.
- D) Un modelo incremental que procese los últimos días y reemplace las ventas que ya existen.

<details><summary>Respuesta</summary>

**D.** Procesar solo lo reciente baja el tiempo, y reemplazar por clave incluye las correcciones. Si solo se agregan filas, una venta corregida aparece dos veces o queda con el valor viejo. La vista mueve las 3 horas a cada consulta.

</details>

**6.** Un modelo de la capa Bronze une ventas con clientes y descarta las ventas canceladas, "porque nadie las usa". Seis meses después, el equipo quiere saber por qué cancelan los clientes. ¿Qué problema muestra este caso?

- A) Faltó una prueba `not_null` en el estado de la venta, que habría impedido descartar las canceladas.
- B) Una regla del negocio se aplicó demasiado pronto, y las capas siguientes ya no pueden ver las canceladas.
- C) Un `JOIN` se hizo antes de Gold, que es la única capa donde se pueden unir dos tablas.
- D) Faltó documentar el filtro, porque con una descripción el equipo habría encontrado las canceladas en Bronze.

<details><summary>Respuesta</summary>

**B.** Bronze ordena nombres y tipos y conserva todas las filas. Las decisiones del negocio van en Silver, donde cada equipo las ve y puede partir de los datos completos. Documentar ayuda a entender el filtro, y no devuelve las filas.

</details>

## Entrega

Los ejercicios 2 y 3: los archivos `.sql` y `.yml`, y la salida de cada `comprobar.py` en el mensaje del pull request.
