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

### Cuando un lote no cumple

| Respuesta | Cuándo |
|---|---|
| Rechazar el lote | El error afecta a todas las filas o a una clave |
| Poner en cuarentena las filas malas | Son pocas y el resto sirve |
| Cargar y avisar | El valor es raro, pero posible |

La cuarentena es una tabla aparte, con la fila original y el motivo. El contrato dice desde qué proporción de filas malas se rechaza el lote completo. Nadie corrige un valor sin preguntar a la fuente qué significa.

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

**1.** Una app de pagos reenvía la solicitud cuando no recibe respuesta. En cada intento genera un `intento_id` nuevo, y la orden, el cliente y el monto son los mismos. En la tabla hay pagos repetidos. ¿Con qué los identificas?

- A) Con el número de orden, el cliente y el monto, porque no cambian entre un intento y otro.
- B) Con `intento_id`, porque es el único valor que identifica cada fila sin confundirla con otra.
- C) Con todas las columnas de la fila, para no borrar dos pagos que solo se parecen en algunas.
- D) Con el cliente y la hora de llegada, porque los reenvíos llegan pocos segundos después.

<details><summary>Respuesta</summary>

**A.** `intento_id` identifica el envío, no el pago. Si comparas todas las columnas, dos intentos nunca van a coincidir, porque ese identificador siempre cambia. El cliente y la hora podrían borrar dos compras reales hechas en el mismo minuto.

</details>

**2.** En una encuesta falta el 15% de los salarios. Al llamar por teléfono a una muestra de esas personas, el equipo descubre que casi todas ganan más de 5000 dólares. Ninguna otra columna de la encuesta lo explica. ¿Qué pasa si reemplazas los vacíos por el promedio de quienes respondieron?

- A) El salario estimado sale más alto que el real, porque se agregan valores que no existían.
- B) El salario estimado no cambia, porque el promedio mantiene el centro de los datos.
- C) El salario estimado es confiable, porque falta solo el 15% de las respuestas.
- D) El salario estimado sale más bajo que el real, porque faltan sobre todo los valores altos.

<details><summary>Respuesta</summary>

**D.** El valor falta por lo alto que es: eso es un faltante MNAR. El promedio de los que respondieron ya está sesgado hacia abajo, y al copiarlo en los vacíos se asigna un salario medio a quienes más ganan.

</details>

**3.** El 6% de las llamadas de un centro de atención no tiene duración. Al agrupar por modelo de teléfono, encuentras que casi todas vienen de un solo modelo, y esa columna está completa. ¿Qué haces con esos vacíos?

- A) Los imputo con el promedio de todas las llamadas, porque el modelo de teléfono no influye en la duración.
- B) Los imputo con llamadas de ese mismo modelo y agrego una columna que indica cuáles faltaban.
- C) Los imputo con cero, porque una llamada sin duración es una llamada que no se atendió.
- D) Quito esas filas, porque el 6% es una proporción pequeña y el resto no cambia.

<details><summary>Respuesta</summary>

**B.** La ausencia se explica con una columna que sí tienes: es un faltante MAR. Si quitas las filas, casi desaparecen los usuarios de ese teléfono. Poner cero inventa llamadas que duraron nada.

</details>

**4.** El contrato de una tabla de ventas dice que el precio es mayor que cero. Hoy llegan 10 000 filas y 40 tienen precio negativo. El resto cumple, y el reporte de las 7:00 depende de esa carga. ¿Qué respuesta conviene dejar escrita en el contrato?

- A) Cargar las 10 000 filas y corregir después, porque 40 errores no cambian el resultado del reporte.
- B) Cambiar los 40 precios a positivos y cargar todo, porque el signo es el único error que tienen.
- C) Cargar las 9960 filas válidas, separar las 40 en cuarentena y avisar a la fuente.
- D) Rechazar el lote completo, porque un contrato que acepta filas con errores deja de servir.

<details><summary>Respuesta</summary>

**C.** Son pocas filas y se pueden separar sin detener el reporte. La cuarentena conserva la evidencia. Cambiar el signo es adivinar: podrían ser devoluciones. Si fallara el 30% del lote, lo razonable sería detenerlo, y ese límite también se escribe en el contrato.

</details>

**5.** El equipo de pagos quiere cambiar la columna `estado`: hoy guarda números, del 1 al 5, y va a guardar texto. Doce procesos la usan. ¿Qué plan reduce más el riesgo de que alguno calcule mal sin que nadie lo note?

- A) Publicar la columna nueva junto a la actual, y retirar la vieja cuando nadie la use.
- B) Hacer el cambio en la columna actual y corregir los procesos que aparezcan con error ese día.
- C) Pedir al primer proceso que convierta el texto a número, para que los otros once no tengan que cambiar.
- D) Avisar a los doce equipos con dos semanas de anticipación y cambiar la columna un lunes por la mañana.

<details><summary>Respuesta</summary>

**A.** Un proceso puede no fallar y calcular mal, por ejemplo si filtra `estado > 3`. Con las dos columnas al mismo tiempo, cada equipo compara su resultado antes de migrar. El aviso solo no impide que alguien lo olvide.

</details>

**6.** El lote de precios de hoy llega con las columnas correctas, sin vacíos y sin filas repetidas. El precio promedio, que lleva meses cerca de 12 dólares, hoy es 0.012. ¿Qué regla del contrato habría detenido la carga?

- A) La unicidad, porque al ser más pequeños los precios se repiten más entre productos.
- B) El precio mayor que cero, porque un valor de 0.012 está demasiado cerca de cero.
- C) El tipo de la columna, porque un precio con tres decimales ya no es el mismo tipo de número.
- D) Un rango esperado para el promedio del lote, porque la unidad cambió y las otras reglas no lo ven.

<details><summary>Respuesta</summary>

**D.** El proveedor empezó a enviar los precios en miles de dólares. El tipo es el mismo y 0.012 es mayor que cero. El error se nota en el resumen del lote, así que el contrato necesita la unidad y un rango para el promedio.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
