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

Las tres primeras se calculan con una consulta:

```
completitud = valores no vacíos / filas
unicidad    = claves distintas / filas
validez     = valores dentro del rango / valores no vacíos
```

### Duplicados

Quitar las filas idénticas no siempre es suficiente. Un sistema puede enviar dos veces el mismo pedido y ponerle un identificador distinto cada vez. Busca qué columnas identifican al pedido, a la lectura o a la llamada, sin importar cuántas veces se envió. Eso es la clave del hecho.

### Números que llegan como texto

`pd.to_numeric(columna, errors="coerce")` deja vacío todo lo que no entiende, y no avisa. Así se pierde un monto con coma decimal, como `"12,50"`. Cambia la coma por punto antes de convertir y compara cuántos faltantes había antes y después:

```python
pd.to_numeric(datos["monto"].str.replace(",", "."), errors="coerce")
```

### Datos que faltan

| Tipo | ¿Por qué falta? | Qué puedes hacer |
|---|---|---|
| MCAR | Por casualidad | Quitar esas filas o llenar los vacíos |
| MAR | Por algo que está en otra columna. Ejemplo: falta cuando la batería está baja, y tienes el nivel de batería | Llenar los vacíos usando esa columna |
| MNAR | Por el mismo valor que falta. Ejemplo: quien gana más no dice cuánto gana | Marcar cuáles faltan, buscar otra fuente y decirlo en el informe |

Llenar un vacío con otro valor se llama imputar. Si usas la media, esas personas parecen clientes promedio, y quizá no lo son. Por eso conviene agregar una columna que diga qué valores faltaban: el modelo puede aprender de eso.

No puedes demostrar que un faltante es MNAR solo con tus datos, porque justo te falta el valor que lo explica. Lo sospechas si sabes cómo se recogieron los datos, y lo compruebas con otra fuente.

Los faltantes también engañan al medir un modelo. Si lo evalúas solo con las filas completas, dejas fuera justo los casos que no pudiste observar. Si esos eran los más difíciles, el modelo parece mejor de lo que es.

### Fechas

Si una fuente cambia el formato de la fecha o la zona horaria, no hay error: la columna sigue siendo una fecha y no tiene vacíos. Para detectarlo, compara la hora en que pasó cada evento con la hora en que llegó. Si una sola fuente tiene una diferencia de varias horas, seguramente está usando otra zona horaria.

### Contrato de datos

Es un acuerdo escrito entre quien envía los datos y quien los usa. Dice qué columnas llegan, de qué tipo, en qué unidad, entre qué valores y cada cuánto. Se revisa en cada carga.

Si quien envía los datos necesita cambiar una columna, publica la versión nueva sin quitar la anterior. Cuando todos usan la nueva, se quita la vieja.

### Si un lote no cumple el contrato

| Qué hacer | Cuándo |
|---|---|
| Rechazar el lote | El error afecta a todas las filas o a una clave |
| Poner en cuarentena las filas malas | Son pocas y el resto sirve |
| Cargar y avisar | El valor es raro, pero posible |

La cuarentena es una tabla aparte donde guardas la fila original y por qué no pasó. El contrato dice cuántas filas malas se aceptan antes de rechazar el lote completo. No corrijas un valor sin preguntarle a la fuente qué significa.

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

**1.** Una app de pagos envía otra vez la solicitud cuando no recibe respuesta. En cada envío crea un `intento_id` nuevo, pero la orden, el cliente y el monto son los mismos. En la tabla hay pagos repetidos. ¿Cómo sabes que dos filas son el mismo pago?

- A) Comparando todas las columnas, para no borrar pagos que solo se parecen.
- B) Comparando la orden, el cliente y el monto, que no cambian entre un envío y otro.
- C) Comparando el cliente y la hora, porque los envíos repetidos llegan casi juntos.
- D) Comparando `intento_id`, porque es distinto en cada fila de la tabla.

<details><summary>Respuesta</summary>

**B.** `intento_id` identifica el envío, no el pago. Si comparas todas las columnas, dos envíos nunca van a ser iguales, porque ese número siempre cambia. Con el cliente y la hora podrías borrar dos compras distintas hechas en el mismo minuto.

</details>

**2.** En una encuesta falta el 15% de los salarios. Al llamar por teléfono a una muestra de esas personas, el equipo descubre que casi todas ganan más de 5000 dólares. Ninguna otra columna de la encuesta lo explica. ¿Qué pasa si reemplazas los vacíos por el promedio de quienes respondieron?

- A) El salario estimado sale más alto que el real, porque se agregan valores que no existían.
- B) El salario estimado no cambia, porque el promedio mantiene el centro de los datos.
- C) El salario estimado es confiable, porque falta solo el 15% de las respuestas.
- D) El salario estimado sale más bajo que el real, porque faltan sobre todo los valores altos.

<details><summary>Respuesta</summary>

**D.** El valor falta por lo alto que es: eso es un faltante MNAR. El promedio de los que respondieron ya está sesgado hacia abajo, y al copiarlo en los vacíos se asigna un salario medio a quienes más ganan.

</details>

**3.** En un centro de atención, el 6% de las llamadas no tiene registrada la duración. Al agrupar por modelo de teléfono, encuentras que casi todas vienen de un solo modelo, y esa columna está completa. ¿Qué haces con esos vacíos?

- A) Los lleno con la duración de otras llamadas de ese modelo, y marco cuáles faltaban.
- B) Quito esas filas, porque el 6% es una proporción pequeña y el resto no cambia.
- C) Los lleno con el promedio de todas las llamadas, sin mirar el modelo.
- D) Los lleno con cero, porque una llamada sin duración es una que nadie atendió.

<details><summary>Respuesta</summary>

**A.** Sabes por qué faltan, porque el modelo de teléfono sí está en los datos. Eso es un faltante MAR. Si quitas las filas, casi desaparecen los usuarios de ese teléfono. Poner cero inventa llamadas que duraron nada.

</details>

**4.** El contrato de una tabla de ventas dice que el precio tiene que ser mayor que cero. Hoy llegan 10 000 filas y 40 tienen precio negativo. Las demás están bien, y hay un reporte que sale a las 7:00 con esos datos. ¿Qué debería pasar con ese lote?

- A) Se cargan las 10 000 filas, porque 40 errores no cambian el resultado del reporte.
- B) Se cambia el signo de los 40 precios y se carga todo, porque es el único error.
- C) Se cargan las 9960 filas buenas, y las 40 van a una tabla aparte para revisarlas.
- D) Se rechaza el lote completo, porque el contrato no acepta ninguna fila con error.

<details><summary>Respuesta</summary>

**C.** Son pocas filas y el resto sirve. La tabla aparte se llama cuarentena, y permite revisar qué pasó. Cambiar el signo es adivinar: pueden ser devoluciones. Si el error estuviera en el 30% de las filas, convendría rechazar el lote. Ese límite también se escribe en el contrato.

</details>

**5.** La columna `estado` guarda números del 1 al 5, y el equipo de pagos la quiere cambiar a texto. Hay 12 procesos que la usan. ¿Cómo haces el cambio sin que alguno empiece a calcular mal?

- A) Creo una columna nueva con el texto, y quito la vieja cuando los 12 ya usen la nueva.
- B) Le pido al primer proceso que convierta el texto a número para los demás.
- C) Cambio la columna y corrijo los procesos que den error ese día.
- D) Aviso a los 12 equipos con dos semanas de anticipación y cambio la columna un lunes.

<details><summary>Respuesta</summary>

**A.** Un proceso puede seguir corriendo y calcular mal, por ejemplo si filtra `estado > 3`. Con las dos columnas a la vez, cada equipo compara sus resultados antes de cambiarse. Avisar ayuda, pero alguien puede olvidarse.

</details>

**6.** Dos sucursales envían sus ventas con la hora en UTC, que en Ecuador va cinco horas adelante. Un día, una de ellas empieza a enviar la hora local. La columna sigue siendo una fecha válida, sin vacíos ni repetidos. ¿Qué control lo habría detectado?

- A) Revisar que la columna de la hora no tenga valores vacíos en ninguna sucursal.
- B) Comparar, por sucursal, la hora de cada venta con la hora en que llegó.
- C) Revisar que la columna de la hora sea de tipo fecha.
- D) Buscar ventas con el mismo identificador.

<details><summary>Respuesta</summary>

**B.** Si una venta llega siempre unos segundos después de ocurrir y de pronto llega cinco horas después, algo cambió en esa sucursal. Los otros tres controles pasan, porque el dato tiene la forma correcta y un significado equivocado. Se mide por sucursal, porque en el promedio de las dos el cambio se ve más pequeño.

</details>

## Entrega

Los ejercicios 2 y 3 con la salida guardada: reinicia el kernel, corre todo y haz commit.
