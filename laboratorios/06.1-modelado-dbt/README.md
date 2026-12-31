# 06.1 Modelado analítico con dbt

> Objetivo: transformar datos crudos en un star schema por capas, con el grano definido y pruebas que detecten cuándo un join multiplica filas.

**Lectura previa:** ["Kimball's Dimensional Data Modeling"](https://www.holistics.io/books/setup-analytics/kimball-s-dimensional-data-modeling/), The Analytics Setup Guidebook, Holistics.

**Referencia:** [How we structure our dbt projects (dbt Labs)](https://docs.getdbt.com/best-practices/how-we-structure/1-guide-overview).

## Contexto

Con dbt escribes las transformaciones en SQL y corren dentro del warehouse. Cada archivo `.sql` crea una tabla o una vista, y se llama modelo. Con `ref()` dices de qué otro modelo lee, y así dbt sabe en qué orden construirlos.

| Capa | Qué hace | Qué no hace |
|---|---|---|
| Raw | Guarda los datos como llegaron | Nada se corrige aquí |
| Bronze (`stg_`) | Ordena nombres y tipos, una tabla por fuente | Ni joins ni reglas de negocio |
| Silver (`int_`) | Limpia, quita versiones viejas, une y define cálculos | No agrega para un reporte |
| Gold (`fct_`, `dim_`) | Star schema listo para consultar | No repite cálculos de Silver |

Otros equipos usan otros nombres para las mismas capas: **staging** es Bronze, **intermediate** es Silver y **marts** es Gold.

`source()` apunta a las tablas crudas y solo se usa en Bronze. De ahí en adelante, todo es `ref()`.

### Star schema

- **Hechos** (`fct_`): lo que ocurre y se mide. Tiene claves y medidas.
- **Dimensiones** (`dim_`): el contexto para agrupar. Cliente, producto, fecha.

El **grano** es lo que representa cada fila de la tabla. Por ejemplo, "un producto dentro de un pedido pagado". Escríbelo antes de empezar con el SQL. Si no lo puedes decir en una frase, la tabla está mezclando dos cosas.

### Joins que multiplican filas

Si un cliente tiene dos direcciones y unes por cliente, sus ventas aparecen dos veces y el total sube. No hay error. Hay dos formas de corregirlo:

- Elegir una fila por clave, como la dirección principal.
- Sumar antes de unir. Por ejemplo, sumar los pagos de cada cita y después unirlos con las citas.

Poner `DISTINCT` al final no lo arregla. Solo quita filas idénticas, y estas tienen al menos una columna distinta.

### Una sola definición

Si Finanzas y Ventas usan `monto_neto`, se calcula una sola vez en Silver y las dos áreas lo leen con `ref()`. Si cada una lo calcula en su reporte, un día una cambia la fórmula y los números dejan de coincidir.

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

Un modelo incremental necesita una clave única. Si llega una venta corregida, dbt la reconoce por la clave y reemplaza la anterior en lugar de agregar otra fila.

### Cuando cambia un dato de una dimensión

Por ejemplo, un cliente se muda de Quito a Cuenca. Hay dos formas de guardarlo:

- **Tipo 1:** cambias Quito por Cuenca. Las ventas que hizo en Quito ahora aparecen en Cuenca.
- **Tipo 2:** agregas otra fila, y cada fila tiene su fecha de inicio y de fin. Las ventas de antes siguen en Quito y las nuevas van a Cuenca.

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

**1.** `stg_envios` tiene una fila por envío y pasa la prueba `unique`. Después, `fct_envios` le agrega los datos de la bodega, uniendo por ciudad, y la misma prueba falla: ahora hay envíos repetidos. Alguien propone poner `SELECT DISTINCT`. ¿Eso lo arregla?

- A) Sí, porque `DISTINCT` deja una sola fila por cada envío.
- B) No. Hay ciudades con más de una bodega. Hay que decidir qué bodega le toca a cada envío.
- C) No hace falta. La prueba ya pasó en `stg_envios` y se puede quitar de `fct_envios`.
- D) No. La fuente mandó envíos repetidos, y hay que quitarlos en `stg_envios`.

<details><summary>Respuesta</summary>

**B.** Antes de unir no había repetidos, así que la fuente está bien. `DISTINCT` solo quita filas idénticas, y estas tienen una bodega distinta. Hay que escribir la regla, por ejemplo usar la bodega desde donde salió el envío.

</details>

**2.** Ventas y Finanzas muestran un margen distinto para marzo. Cada equipo calcula la fórmula en su propio tablero: uno resta los envíos y el otro no. ¿Cómo evitas que vuelva a pasar?

- A) Con la fórmula en un solo modelo de Silver, que lean los dos tableros.
- B) Con el margen ya calculado en la tabla cruda.
- C) Con la fórmula en la documentación, para que cada equipo la copie.
- D) Con las dos fórmulas, pero con un nombre distinto para cada margen.

<details><summary>Respuesta</summary>

**A.** Los dos equipos tienen que acordar la fórmula y escribirla una sola vez. Así, el próximo cambio llega a los dos. Si cada equipo la copia, uno la va a actualizar y el otro no. La tabla cruda conserva lo que envió la fuente, sin reglas del negocio.

</details>

**3.** Una tabla tiene una fila por cada producto de cada pedido: `pedido_id`, `producto_id`, `monto` y `costo_envio`. El costo de envío es del pedido completo y se repite en cada fila. Un reporte suma `costo_envio` y el total es el doble del real. ¿Por qué?

- A) Hay pedidos repetidos, y la prueba `unique` en `pedido_id` los habría encontrado.
- B) Faltan productos en la tabla, y por eso el costo se reparte entre menos filas.
- C) Se suma un dato del pedido en una tabla que tiene una fila por producto.
- D) El reporte debe sumar por producto y no por pedido, porque así se cargó la tabla.

<details><summary>Respuesta</summary>

**C.** Cada fila es un producto, no un pedido. A eso se le llama grano. Un pedido con tres productos cuenta su envío tres veces. `pedido_id` se repite a propósito, así que `unique` fallaría siempre. El costo de envío va en una tabla con una fila por pedido.

</details>

**4.** Una vendedora trabajó en Quito hasta mayo y desde junio trabaja en Guayaquil. En la tabla de vendedores se cambió Quito por Guayaquil. Ahora el reporte de marzo dice que sus ventas fueron en Guayaquil. ¿Cómo lo corriges?

- A) Guardando una copia de la tabla de vendedores por cada venta.
- B) Guardando la ciudad actual y la anterior en dos columnas.
- C) Generando otra vez el reporte de marzo cada vez que alguien cambie de ciudad.
- D) Guardando una fila por cada ciudad, con sus fechas de inicio y de fin.

<details><summary>Respuesta</summary>

**D.** Cada venta se une con la ciudad que estaba vigente ese día, y así se conserva la historia. Se llama dimensión de tipo 2. Con dos columnas alcanza para un solo cambio: si la vendedora se muda otra vez, pierdes Quito.

</details>

**5.** Una tabla de 800 millones de ventas se construye completa cada noche y tarda 3 horas. Cada día llega 1 millón de ventas nuevas, y algunas ventas se corrigen hasta 3 días después. ¿Cómo haces para que tarde menos sin perder las correcciones?

- A) Construyendo la tabla completa una vez por semana en lugar de cada noche.
- B) Cambiando la tabla por una vista, que siempre muestra los datos actuales.
- C) Procesando los últimos días y reemplazando las ventas que ya estaban.
- D) Agregando cada noche solo las ventas del último día al final de la tabla.

<details><summary>Respuesta</summary>

**C.** Se llama modelo incremental. Si solo agregas las ventas del último día, una venta corregida se queda con el valor viejo o aparece dos veces. Una vista no guarda nada: cada persona que la consulte esperaría las 3 horas.

</details>

**6.** `stg_pedidos` es el primer modelo que lee los datos crudos. Está en la capa Bronze, que otros equipos llaman staging. ¿Cuál de estos cambios va ahí?

- A) Quitar los pedidos cancelados, porque ningún reporte los usa hoy.
- B) Unir cada pedido con la ciudad del cliente, para no repetir ese join después.
- C) Cambiar el nombre `fec_ped` por `fecha_pedido` y convertirlo de texto a fecha.
- D) Sumar los pedidos de cada semana, que es lo que pide Finanzas.

<details><summary>Respuesta</summary>

**C.** En esta capa solo se ordenan nombres y tipos, y quedan todas las filas. Si quitas los cancelados, el día que alguien pregunte por qué cancelan los clientes no los va a encontrar. Los joins y las reglas del negocio van en Silver (intermediate), y los totales, en Gold (marts).

</details>

## Entrega

Los ejercicios 2 y 3: los archivos `.sql` y `.yml`, y la salida de cada `comprobar.py` en el mensaje del pull request.
