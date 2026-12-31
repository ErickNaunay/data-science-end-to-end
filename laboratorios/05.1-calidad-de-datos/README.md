# 05.1 Calidad de datos: diagnóstico y limpieza

> Objetivo: diagnosticar duplicados, faltantes, formatos y zonas horarias, justificar cómo se corrige cada uno y escribir un contrato que avise cuando la fuente cambie.

**Lectura previa:** ["'Everyone wants to do the model work, not the data work': Data Cascades in High-Stakes AI"](https://storage.googleapis.com/gweb-research2023-media/pubtools/5936.pdf), Sambasivan y otros, Google Research, 2021. Lee las secciones 1, 4.1 y 4.3.

**Referencias:**

- [Flexible Imputation of Missing Data: MCAR, MAR y MNAR (Stef van Buuren)](https://stefvanbuuren.name/fimd/sec-MCAR.html)
- [What Is a Data Contract? (IBM)](https://www.ibm.com/think/topics/data-contract)

## Contexto

| Dimensión | Pregunta | Ejemplo de falla |
|---|---|---|
| Completitud | ¿Falta algo? | El 10% de las lecturas no tiene temperatura |
| Unicidad | ¿Cada hecho aparece una vez? | El mismo pedido llegó dos veces |
| Validez | ¿Cumple el tipo y el rango? | Una temperatura de -999 |
| Consistencia | ¿Significa lo mismo en todas las fuentes? | Una sucursal envía hora local y otra UTC |
| Precisión | ¿Coincide con la realidad? | El precio guardado no es el que se cobró |

### Duplicados

Quitar filas idénticas no alcanza. Un productor que reintenta puede generar un identificador nuevo en cada envío. Hay que buscar la clave del hecho: qué columnas identifican un pedido, una lectura o una llamada, sin importar cuántas veces se envió.

### Números que llegan como texto

`pd.to_numeric(columna, errors="coerce")` convierte en faltante lo que no entiende, sin avisar. Un monto con coma decimal, como `"12,50"`, se pierde así. Cambia la coma por punto antes de convertir y compara cuántos faltantes había antes y después:

```python
pd.to_numeric(datos["monto"].str.replace(",", "."), errors="coerce")
```

### Faltantes

| Mecanismo | De qué depende que falte | Qué puedes hacer |
|---|---|---|
| MCAR | De nada | Quitar esas filas o imputar |
| MAR | De otra columna que tienes | Imputar usando esa columna |
| MNAR | Del valor que falta | Marcarlo, buscar otra fuente y declararlo |

Imputar con la media a quienes no responden los hace parecer clientes promedio. Si además conservas una columna que dice `falta_x`, el modelo puede usar la ausencia como señal.

MNAR no se demuestra con los datos que tienes, porque depende de lo que no ves. Se sospecha por cómo se generan y se comprueba con otra fuente.

### Fechas

Un cambio de formato o de zona horaria puede pasar sin error: el tipo sigue siendo fecha y no hay nulos. Compara la hora del evento con la hora en que llegó. Un desfase de varias horas en un solo productor indica la zona.

### Contrato de datos

Es un acuerdo con versión entre quien produce y quien consume. Dice qué columnas llegan, con qué tipo, unidad, rango y significado, y cada cuánto. Se comprueba en cada carga.

Si el productor necesita cambiar un campo, publica una versión nueva junto a la anterior. Los consumidores migran, y después se retira la vieja.

## Ejercicio 1: lecturas de sensores

**Notebook:** [`ejercicio1_sensores.ipynb`](./starter/ejercicio1_sensores.ipynb).

1. Quita filas idénticas y encuentra la clave que detecta los reenvíos (`TODO 1`).
2. Convierte la temperatura a número y descarta valores imposibles (`TODO 2`).
3. Lee dos formatos de fecha y corrige la zona horaria. Compruébalo con el desfase por productor (`TODO 3`).
4. Mira de qué depende que falte la temperatura, nombra el mecanismo e imputa sin perder la marca (`TODO 4` y `TODO 5`).
5. Valida un lote nuevo contra un contrato. El tipo es correcto y la unidad cambió (`TODO 6`).

## Ejercicio 2: duplicados, claves y formatos

**Notebook:** [`ejercicio2_pedidos.ipynb`](./starter/ejercicio2_pedidos.ipynb), con los pedidos de una tienda.

1. Cuenta y quita las filas idénticas.
2. Encuentra la clave de una línea de pedido y quita los reenvíos.
3. Convierte los montos sin perder los que usan coma decimal.
4. Lleva todas las fechas a UTC.
5. Calcula el desfase por canal y comprueba el paso 4.

## Ejercicio 3: faltantes y cambio de esquema

**Notebook:** [`ejercicio3_citas.ipynb`](./starter/ejercicio3_citas.ipynb), con las citas de un hospital.

1. Convierte la satisfacción a número.
2. Encuentra de qué depende que falte y nombra el mecanismo.
3. Compara el ingreso confirmado de quienes respondieron y de quienes no. Nombra el mecanismo.
4. Crea el indicador de faltante e imputa por tramo de espera.
5. Escribe la función que valida un lote contra el contrato y encuentra los dos cambios.

La última celda de los ejercicios 2 y 3 dice `OK` o `revisa` por cada paso.

## Preguntas

**1.** Una app reenvía un pago cuando no recibe respuesta y genera un `intento_id` nuevo cada vez. ¿Con qué clave quitas los repetidos?

- A) Con `intento_id`, porque identifica cada fila de forma única.
- B) Con todas las columnas, incluida `intento_id`, para no perder pagos.
- C) Con la fecha de llegada, porque los reenvíos llegan más tarde.
- D) Con el número de orden y el monto, que no cambian entre intentos.

<details><summary>Respuesta</summary>

**D.** `intento_id` identifica el envío. Todas las columnas juntas nunca coinciden, porque `intento_id` cambia. Hace falta algo que nombre el pago.

</details>

**2.** En una encuesta faltan más respuestas de salario entre quienes ganan más. No tienes ninguna otra columna que lo explique. ¿Qué mecanismo es?

- A) MNAR, porque la ausencia depende del valor que no llegó.
- B) MCAR, porque la encuesta se envió a todos por igual.
- C) MAR, porque se puede imputar con el promedio del salario.
- D) MAR, porque la ausencia se ve en los datos que sí llegaron.

<details><summary>Respuesta</summary>

**A.** Imputar con el promedio de quienes respondieron baja el salario estimado justo de quienes más ganan.

</details>

**3.** El 6% de las llamadas no tiene duración. Casi todas son de un modelo de teléfono, y tienes el modelo en cada fila. ¿Qué mecanismo es y qué haces?

- A) MCAR. Quitas esas filas, porque el 6% es una proporción pequeña.
- B) MNAR. No imputas, porque la duración depende del valor que falta.
- C) MAR. Imputas con llamadas del mismo modelo y marcas cuáles faltaban.
- D) MAR. Imputas con cero, porque una llamada sin duración no ocurrió.

<details><summary>Respuesta</summary>

**C.** La ausencia depende de una columna que sí tienes. Quitar las filas dejaría casi fuera a los usuarios de ese teléfono.

</details>

**4.** Una sucursal empieza a enviar `03/04/2026 08:00` en hora local, en lugar de UTC. La columna sigue siendo fecha y no hay nulos. ¿Qué control lo detecta?

- A) Una prueba de que la columna no tenga valores nulos.
- B) Una prueba de que la columna tenga el tipo fecha.
- C) Una prueba de que no existan eventos con el mismo identificador.
- D) Comparar, por sucursal, la hora del evento con la de llegada.

<details><summary>Respuesta</summary>

**D.** Las otras tres pasan sin problema. El desfase de varias horas aparece solo en esa sucursal.

</details>

**5.** El equipo de pagos quiere cambiar `estado` de número a texto. Lo usan 12 procesos. ¿Qué reduce más el riesgo?

- A) Avisar por correo y hacer el cambio el lunes en la misma columna.
- B) Publicar una versión nueva junto a la actual y retirar la vieja después.
- C) Pedir al primer proceso que lo convierta a número para los demás.
- D) Hacer el cambio y corregir los procesos que empiecen a fallar.

<details><summary>Respuesta</summary>

**B.** Un proceso puede no fallar y calcular mal. Con las dos versiones a la vez, cada equipo migra y comprueba su resultado.

</details>

**6.** Un lote de precios llega con el tipo correcto, sin nulos y sin repetidos. El promedio pasó de 12 a 0.012. ¿Qué parte del contrato lo habría detenido?

- A) El tipo de la columna, porque cambió la cantidad de decimales.
- B) La lista de columnas, porque llegó un campo que no existía.
- C) El rango esperado del promedio, porque la unidad cambió.
- D) La unicidad, porque los precios más pequeños se repiten más.

<details><summary>Respuesta</summary>

**C.** El precio ahora viene en miles. El tipo es el mismo y cada valor parece posible por separado. Por eso el contrato incluye la unidad y un rango para el resumen.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
