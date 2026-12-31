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

`pipeline.py` corre las etapas en orden para las fechas que le pases. Hace en tu terminal lo que hace un flow de Kestra: reintenta la extracción cuando falla la red, se detiene si una etapa falla y recibe la fecha como parámetro. Para que corra sola cada noche, se empaqueta en una imagen (03.2) y se llama desde un flow con la fecha de la ejecución (04.2).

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

## Preguntas

**1.** Una cadena de cinco etapas falla en la tercera. Las etapas 4 y 5 corren igual, con los datos de ayer. ¿Qué problema es?

- A) Ninguno, porque el tablero sigue mostrando información.
- B) Un problema de la fuente, que no envió los datos de hoy.
- C) El tablero muestra datos viejos sin avisar que lo son.
- D) Un problema de reintentos, porque la etapa 3 necesita más.

<details><summary>Respuesta</summary>

**C.** Es peor que un tablero caído: nadie sabe que debe desconfiar. Cada etapa debe correr solo si la anterior terminó bien.

</details>

**2.** El contrato rechazó el lote del martes. El miércoles llegó bien y se cargó. ¿Cómo queda el martes?

- A) Incluido en la carga del miércoles, que trae todo lo pendiente.
- B) Cargado con los valores que sí cumplían el contrato.
- C) Igual que el lunes, porque la tabla conserva el último valor.
- D) Perdido, hasta que alguien lo vuelva a correr con su fecha.

<details><summary>Respuesta</summary>

**D.** El contrato evitó datos incorrectos y dejó un hueco. Recuperarlo es otro paso, y conviene tener una alerta que lo recuerde.

</details>

**3.** La cadena guarda el JSON original y las tablas transformadas. Alguien propone borrar el JSON para ahorrar espacio. ¿Qué se pierde?

- A) La posibilidad de consultar las tablas desde un tablero.
- B) La posibilidad de corregir una transformación y repetirla.
- C) Las pruebas de dbt, que se ejecutan sobre los archivos JSON.
- D) El historial de ejecuciones que guarda el orquestador.

<details><summary>Respuesta</summary>

**B.** Las tablas ya pasaron por las reglas de hoy. Si una regla está mal, sin el original no hay de dónde partir.

</details>

**4.** ¿Qué etapa de esta cadena tiene sentido reintentar cinco veces?

- A) La carga, cuando un valor no cumple el contrato.
- B) dbt, cuando una prueba `unique` encuentra repetidos.
- C) La extracción, cuando la API responde que no está disponible.
- D) La OBT, cuando tiene más filas que la tabla de hechos.

<details><summary>Respuesta</summary>

**C.** Las otras tres fallan por los datos o por el código. Repetirlas da el mismo resultado.

</details>

**5.** La tabla de hechos tiene 10 000 filas, cada una con una clave distinta. La OBT tiene 10 000 filas y 9 950 claves distintas. ¿Qué pasó?

- A) Se repitieron unas filas y se perdieron otras en la misma cantidad.
- B) Nada, porque el número de filas es el mismo en las dos.
- C) La OBT perdió 50 filas y conservó todas las demás.
- D) La tabla de hechos tenía 50 filas con la clave vacía.

<details><summary>Respuesta</summary>

**A.** Por eso se compara el número de filas y también el de claves distintas. Un join que filtra y otro que multiplica pueden compensarse.

</details>

**6.** La fuente cambió la duración de segundos a minutos. El tipo no cambió y no hay nulos. ¿Dónde conviene detectarlo?

- A) En el tablero, cuando alguien note que los viajes son muy cortos.
- B) En la carga, antes de que entre a la base.
- C) En la OBT, al comparar el número de filas con los hechos.
- D) En Gold, con una prueba `relationships` sobre la duración.

<details><summary>Respuesta</summary>

**B.** Mientras más tarde se detecta, más tablas hay que corregir. En la carga solo se rechaza un archivo.

</details>

## Entrega

La carpeta `bicicletas/` con los siete `TODO` resueltos y la salida de `comprobar.py 2` y `comprobar.py 3` en el mensaje del pull request. Las carpetas `lago/` y `salida/` y el archivo `.duckdb` no se suben. Hoy vence el [PSet 2](../../psets/pset-02/README.md).
