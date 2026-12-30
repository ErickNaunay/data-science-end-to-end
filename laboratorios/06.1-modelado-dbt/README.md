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

**1.** `stg_envios` pasa `unique` en `envio_id`. `fct_envios`, que lo une con `stg_bodegas` por ciudad, falla esa misma prueba. ¿Cuál es la causa más probable?

- A) La prueba está mal configurada, porque `envio_id` ya se validó antes.
- B) La fuente envió dos veces los mismos envíos durante la noche.
- C) Hay ciudades con más de una bodega, y el join repite sus envíos.
- D) `fct_envios` se construyó antes de que terminara `stg_envios`.

<details><summary>Respuesta</summary>

**C.** La clave era única antes del join y dejó de serlo después. Hay que decidir qué bodega corresponde a cada envío o unir por una clave más precisa.

</details>

**2.** Dos tableros muestran un margen distinto para el mismo mes. Cada uno lo calcula en su herramienta. ¿Dónde conviene definirlo?

- A) En un modelo de Silver que los dos lean con `ref()`.
- B) En los dos tableros, con la fórmula escrita en la documentación.
- C) En la tabla cruda, para que esté cerca de la fuente.
- D) En una hoja de cálculo que los dos equipos puedan editar.

<details><summary>Respuesta</summary>

**A.** Con una sola definición, un cambio llega a los dos. En la tabla cruda no: Raw y Bronze conservan lo que envió la fuente.

</details>

**3.** ¿Cuál es el grano de una tabla con las columnas `pedido_id`, `producto_id`, `cantidad` y `monto`?

- A) Una fila por pedido, porque empieza con `pedido_id`.
- B) Una fila por producto dentro de cada pedido.
- C) Una fila por producto, porque tiene su cantidad y su monto.
- D) Una fila por cliente, porque cada pedido tiene un solo cliente.

<details><summary>Respuesta</summary>

**B.** `pedido_id` se repite cuando el pedido tiene varios productos. Sumar aquí una columna del pedido completo, como el costo de envío, la contaría varias veces.

</details>

**4.** Una venta tiene `producto_id = 88` y ese producto no está en `dim_producto`. ¿Qué prueba lo detecta?

- A) `unique` sobre `producto_id` en la tabla de hechos.
- B) `not_null` sobre `producto_id` en la tabla de hechos.
- C) `accepted_values` sobre `producto_id` en la dimensión.
- D) `relationships` entre los hechos y la dimensión.

<details><summary>Respuesta</summary>

**D.** El valor existe y no es nulo. Lo que falta es su pareja. Sin esta prueba, un `JOIN` descarta la venta y el total baja.

</details>

**5.** Un modelo Bronze une ventas con clientes y descarta las ventas canceladas. ¿Qué problema trae?

- A) Nadie más adelante puede usar las canceladas sin volver a la fuente.
- B) Ninguno, porque así las capas siguientes reciben menos filas.
- C) dbt no permite joins en los modelos que usan `source()`.
- D) Las pruebas `unique` dejan de funcionar en las capas siguientes.

<details><summary>Respuesta</summary>

**A.** Un análisis de cancelaciones las necesita. Bronze ordena nombres y tipos. Las decisiones de negocio van en Silver, donde se ven.

</details>

**6.** Alguien corrige filas repetidas en `fct_ventas` con `SELECT DISTINCT`. La prueba pasa. ¿Qué puede seguir mal?

- A) La tabla ahora ocupa más espacio que antes del cambio.
- B) dbt vuelve a construir la tabla completa en cada ejecución.
- C) El join sigue siendo incorrecto y pudo elegir mal o borrar ventas iguales.
- D) Las dimensiones pierden las filas que no tienen ventas.

<details><summary>Respuesta</summary>

**C.** Dos ventas legítimas con los mismos valores se convierten en una. El arreglo va en la causa: el grano del join.

</details>

## Entrega

Los ejercicios 2 y 3: los archivos `.sql` y `.yml`, y la salida de cada `comprobar.py` en el mensaje del pull request.
