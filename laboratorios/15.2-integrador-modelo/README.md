# 15.2 Laboratorio Integrador II

> Objetivo: armar la cadena completa de un modelo, de los datos a la decisión: warehouse, entrenamiento, registro, predicción semanal, monitoreo y recomendación.

Sin lectura previa.

## Contexto

### Caso

Dos hoteles de Portugal, uno de ciudad y uno de playa. Cada lunes, el área de ingresos decide qué habitaciones de la semana vuelve a vender porque cree que esa reserva se va a cancelar.

| Error | Qué pasa | Costo |
|---|---|---|
| Se revende y el huésped llega | Hay que alojarlo en otro hotel | 200 euros |
| No se revende y se cancela | La habitación queda vacía | 100 euros |

### Datos

`reservas_hotel.parquet` tiene 119 208 reservas con llegada entre julio de 2015 y agosto de 2017, de [Hotel booking demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand). Las publicaron Antonio, de Almeida y Nunes en [*Data in Brief*, 22 (2019)](https://doi.org/10.1016/j.dib.2018.11.126), con licencia CC BY 4.0. Se quitaron las reservas sin huéspedes y dos tarifas imposibles.

| Periodo | Llegadas | Para qué |
|---|---|---|
| Entrenamiento | Hasta diciembre de 2016 | Ajustar los modelos |
| Validación | Enero a abril de 2017 | Umbral y selección |
| Producción | Mayo a agosto de 2017 | Hace de futuro. No se toca hasta el monitoreo |

### Decisión de cada mes

| Decisión | Cuándo |
|---|---|
| Retirar | El modelo cuesta igual o más que no usarlo |
| Ajustar | Todavía conviene, pero el recall cayó por debajo de 85% del de validación |
| Mantener | En los demás casos |

El PSI de `lead_time` se compara contra el mismo mes del año anterior. Su umbral sale de los datos, como en la 14.1: el percentil 99 del PSI de 300 muestras de ese mes, del mismo tamaño que el mes que se mide. Si lo pasa, `alerta_psi` avisa que llegan otras reservas. No cambia la decisión: si el recall se sostiene, es deriva de datos sin daño y se vigila.

### Cadena

| Archivo | Qué hace | Clase |
|---|---|---|
| `cargar.py` | Lleva el archivo a DuckDB, revisa duplicados y asigna el periodo | 05.1 y 05.2 |
| `comun.py` | Columnas, preparación y costos | 09.2 |
| `entrenar.py` | Tres modelos, umbral por costo, selección con intervalo y registro | 10.2 a 11.2 y 13.1 |
| `puntuar.py` | Predicción por lotes con linaje | 12.1 |
| `monitorear.py` | Costo, recall, PSI, error por grupo, decisión y rollback | 13.2 a 15.1 |

## Preparación

El servidor de MLflow tiene que responder en el puerto 5050. En el Codespace, compruébalo desde la raíz del repositorio. Si estaba detenido, este comando lo levanta:

```
bash .devcontainer/mlflow-server.sh
```

En tu computador, levántalo como en la [Preparación de la 10.2](../10.2-experimentos-mlflow-1/README.md#preparación).

## Ejercicio 1: hotel de ciudad

**Carpeta:** [`ciudad/`](./starter/ciudad/). Corre la cadena completa antes de tocar nada:

```
cd laboratorios/15.2-integrador-modelo/starter/ciudad
python cargar.py
python entrenar.py
python puntuar.py 2017-08-07
python monitorear.py
```

Un costo de 0 euros y un recall de 1 no son una buena noticia.

1. En `comun.py`, quita la columna que se conoce después (`TODO 1`).
2. En `entrenar.py`, elige el umbral por costo (`TODO 2`) y exige que el intervalo esté sobre cero (`TODO 3`). Vuelve a entrenar.
3. En `puntuar.py`, evita que repetir la semana duplique filas (`TODO 4`). Córrelo dos veces.
4. En `monitorear.py`, mide a quién se reubica solo entre los que llegaron (`TODO 5`).
5. Haz un rollback y puntúa la semana otra vez. Revisa la versión en la tabla:

   ```
   python monitorear.py rollback
   python puntuar.py 2017-08-07
   ```

## Ejercicio 2: hotel de playa, del dato al modelo registrado

**Carpeta:** [`playa/`](./starter/playa/).

1. En `cargar.py`, asigna el periodo de cada reserva.
2. En `comun.py`, elige las columnas que se conocen al reservar.
3. En `entrenar.py`, elige el umbral más barato.
4. Decide si un modelo le gana al champion.
5. Registra cada versión con su umbral y sus alias.

```
python cargar.py
python entrenar.py
python comprobar.py
```

## Ejercicio 3: hotel de playa, del despliegue a la decisión

En la misma carpeta, con los cinco pasos del ejercicio 2 en `OK`.

1. En `puntuar.py`, arma las predicciones con su linaje.
2. Guarda la semana sin duplicar.
3. En `monitorear.py`, decide cada mes: mantener, ajustar o retirar.
4. Mide a quién se reubica.
5. En `decision.md`, escribe la diapositiva para la gerencia: título con el ahorro y cuatro líneas, 100 palabras como máximo.

```
python puntuar.py 2017-08-07
python monitorear.py
python comprobar.py
```

## Preguntas

**1.** Un modelo predice qué citas médicas se van a cancelar. Su AUC es de 1.00. Entre sus columnas están los días que faltan para la cita, la especialidad y el motivo de cancelación. ¿Qué haces?

- A) Limito la profundidad de los árboles, porque un AUC de 1.00 muestra que el modelo memorizó.
- B) Quito los días que faltan para la cita y mido otra vez, porque cambian cada día.
- C) Quito el motivo de cancelación y mido otra vez, porque solo existe si la cita ya se canceló.
- D) Lo publico, porque el AUC se midió con citas que el modelo no había visto.

<details><summary>Respuesta</summary>

**C.** Un resultado perfecto casi siempre es una fuga. La columna está llena solo en las citas canceladas, así que contiene la respuesta. Si el modelo solo hubiera memorizado, el AUC con citas nuevas sería bajo.

</details>

**2.** Un hotel elige entre dos modelos de cancelación. El boosting tiene un AUC de 0.86 y la logística, de 0.84. La diferencia de costo por reserva, boosting menos logística, tiene un intervalo del 95% de −0.7 a 0.6 euros. ¿Cuál registras como champion?

- A) El boosting: ordena mejor las reservas, y con más datos esa ventaja va a bajar el costo.
- B) Ninguno, hasta tener datos suficientes para que uno gane en las dos métricas.
- C) El boosting: el intervalo llega a −0.7, así que puede ahorrar más de lo que puede perder.
- D) La logística: el costo no se distingue y es más simple de explicar y de mantener.

<details><summary>Respuesta</summary>

**D.** El hotel decide con el costo, y ahí hay un empate. Dos puntos de AUC que no cambian el costo no justifican un modelo más difícil de mantener. Esperar tampoco es gratis: mientras tanto el hotel sigue sin modelo.

</details>

**3.** El modelo del hotel usa los días de anticipación con que se hace la reserva. En julio, su PSI contra todo el año anterior es de 0.6. Contra julio del año anterior es de 0.004. ¿Qué concluyes?

- A) Que el PSI no sirve aquí: da dos valores distintos para la misma columna.
- B) Que es la temporada: este julio se parece al del año anterior.
- C) Que hay deriva: un PSI de 0.6 supera cualquier límite, y conviene reentrenar en julio.
- D) Que hay deriva desde hace un año: por eso los dos julios se parecen y el resto no.

<details><summary>Respuesta</summary>

**B.** El PSI siempre compara con una referencia, y aquí cambia la referencia. Contra el año entero, cada verano parece una deriva. La pregunta útil es si este julio es distinto de un julio normal.

</details>

**4.** El lote del lunes, a las 6:00, puntuó las reservas de la semana con una versión que tiene un error. A las 10:00 mueves el alias a la versión anterior. ¿Está resuelto?

- A) No: hay que reentrenar la versión anterior con los datos del lunes antes de usarla.
- B) Sí: el alias apunta a la versión anterior y el hotel ya recibe las predicciones correctas.
- C) No: las predicciones de las 6:00 siguen guardadas. Hay que puntuar otra vez la semana.
- D) Sí, desde el próximo lunes: hasta entonces conviene no tocar las predicciones de la semana.

<details><summary>Respuesta</summary>

**C.** En un proceso por lotes, el alias solo cambia los lotes que vienen. El hotel está decidiendo con la tabla de las 6:00. Al repetir el lote tiene que reemplazar esas filas, no agregar otras.

</details>

**5.** En agosto, el modelo le costó al hotel 110 000 euros. Sin modelo habría costado 112 000. El recall cayó al 70% del que tenía en validación. El criterio dice: ajustar si el recall baja del 85% del de validación, y retirar si el modelo cuesta igual o más que no usarlo. ¿Qué decides?

- A) Esperar a septiembre: un solo mes no alcanza para tomar ninguna de las dos decisiones.
- B) Ajustar: todavía ahorra 2000 euros, y el recall ya pasó el límite que pide actuar.
- C) Retirar: el ahorro es de solo 2000 euros, y en septiembre puede ser negativo.
- D) Mantener: el modelo sigue costando menos que no usarlo, que es lo que importa.

<details><summary>Respuesta</summary>

**B.** El criterio se escribió antes para no discutirlo con la presión del momento. No se cumple la condición de retiro y sí la de ajuste. Que falten 2000 euros para llegar al límite es la razón para empezar hoy.

</details>

**6.** El hotel acepta más reservas que habitaciones porque el modelo estima cuántas se van a cancelar. A veces se equivoca y hay que enviar a un huésped a otro hotel. Quieres saber si eso afecta más a los huéspedes de algún país. ¿Qué proporción calculas para cada país?

- A) Huéspedes enviados a otro hotel, divididos para los que llegaron a hospedarse.
- B) Huéspedes enviados a otro hotel, divididos para todas las reservas de ese país.
- C) Reservas canceladas, divididas para todas las reservas de ese país.
- D) Huéspedes enviados a otro hotel, divididos para el total de enviados a otro hotel.

<details><summary>Respuesta</summary>

**A.** El daño es llegar y no tener habitación, así que solo cuentan los que llegaron. Si incluyes las canceladas, un país con muchas cancelaciones parece menos afectado. Dividir para el total de enviados muestra de dónde son, no qué riesgo tenía cada uno.

</details>

## Entrega

La carpeta `playa/` con tu código, `decision.md`, `monitoreo.csv` y `costo.png`. El archivo `playa.duckdb` no se sube. Hoy vence el [PSet 4](../../psets/pset-04/README.md).
