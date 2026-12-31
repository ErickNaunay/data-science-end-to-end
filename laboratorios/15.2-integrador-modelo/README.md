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

**1.** Un modelo de cancelación de citas tiene AUC de 1.00 y entre sus columnas está `motivo_cancelacion`. ¿Qué haces?

- A) Quitar la columna y volver a medir, porque se llena después.
- B) Llevarlo a producción, porque no se puede mejorar.
- C) Bajar la profundidad de los árboles para regularizarlo.
- D) Reemplazar sus valores nulos por la moda.

<details><summary>Respuesta</summary>

**A.** El motivo existe solo si la cita ya se canceló. En producción la columna llega vacía y el modelo no sirve.

</details>

**2.** El boosting tiene AUC de 0.86 y la logística de 0.84. La diferencia de costo por reserva tiene un intervalo de [−0.7, 0.6]. ¿Cuál registras como champion?

- A) El boosting, porque ordena mejor las reservas.
- B) La logística: su costo no se distingue y es más simple.
- C) Los dos, y se alternan cada semana.
- D) Ninguno, hasta que uno gane en las dos métricas.

<details><summary>Respuesta</summary>

**B.** La decisión se toma con el costo. Un AUC mayor que no baja el costo no cambia nada para el hotel.

</details>

**3.** El PSI de `lead_time` en julio, contra todo el año anterior, es 0.6. Contra julio del año anterior es 0.004, bajo su umbral. ¿Qué concluyes?

- A) Que hay deriva y conviene reentrenar esta semana.
- B) Que el PSI no sirve para variables de tiempo.
- C) Que julio del año anterior tenía datos dañados.
- D) Que es la temporada: en verano se reserva con más anticipación.

<details><summary>Respuesta</summary>

**D.** La referencia tiene que ser comparable. Contra el año entero, cada verano parecería una deriva.

</details>

**4.** Haces el rollback del modelo a las 10:00. El lote del lunes salió a las 6:00 con la versión mala. ¿Qué falta?

- A) Volver a puntuar la semana, y que reemplace las filas de la mañana.
- B) Nada, porque el alias ya apunta a la versión anterior.
- C) Reentrenar la versión anterior con los datos del lunes.
- D) Borrar la versión mala del registro de modelos.

<details><summary>Respuesta</summary>

**A.** El alias cambia los lotes que vienen. Las predicciones ya guardadas siguen siendo de la versión mala hasta que se repite el lote.

</details>

**5.** En agosto el modelo cuesta 110 000 euros y no usarlo habría costado 112 000. El recall bajó al 70% del de validación. ¿Qué decides con el criterio del laboratorio?

- A) Mantener, porque todavía ahorra 2000 euros.
- B) Retirar, porque el recall cayó.
- C) Ajustar: aún conviene, y el recall ya pasó su límite.
- D) Esperar a septiembre sin hacer nada.

<details><summary>Respuesta</summary>

**C.** Retirar corresponde cuando cuesta igual o más que no usarlo. Aquí falta poco, y por eso se corrige ahora.

</details>

**6.** Mides a cuántos huéspedes de cada país se reubica e incluyes las reservas canceladas. ¿Qué error cometes?

- A) Ninguno, porque son reservas de esos países.
- B) Cuentas dos veces a quien reservó más de una vez.
- C) Mezclas países con distinto número de reservas.
- D) Cuentas como daño a personas que nunca llegaron.

<details><summary>Respuesta</summary>

**D.** El daño es llegar y no tener habitación. El denominador son los que llegaron.

</details>

## Entrega

La carpeta `playa/` con tu código, `decision.md`, `monitoreo.csv` y `costo.png`. El archivo `playa.duckdb` no se sube. Hoy vence el [PSet 4](../../psets/pset-04/README.md).
