# Semana 15, Sesión 2: Laboratorio Integrador II

> Objetivo: aplicar de forma integrada los temas de modelado, despliegue, monitoreo y comunicación del curso.

**Sin lectura nueva.**

## El caso

Dos hoteles en Portugal, uno de ciudad y uno de playa. Cada lunes, el área de ingresos decide qué habitaciones de las llegadas de esa semana vuelve a vender, apostando a que esas reservas se van a cancelar. Las dos formas de equivocarse no cuestan lo mismo:

| Error | Qué pasa | Costo |
|---|---|---|
| Se sobrevende y el huésped llega | Hay que alojarlo en otro hotel | 200 euros |
| No se sobrevende y la reserva se cancela | La habitación queda vacía | 100 euros |

Tu trabajo: un modelo que estime la probabilidad de cancelación de cada reserva, puesto a correr cada lunes, vigilado mes a mes y explicado al stakeholder del negocio.

## Los datos

[`starter/reservas_hotel.parquet`](./starter/reservas_hotel.parquet): 119 208 reservas con llegada entre el 1 de julio de 2015 y el 31 de agosto de 2017, de [Hotel booking demand](https://www.kaggle.com/datasets/jessemostipak/hotel-booking-demand) (Kaggle). Las publicaron Nuno Antonio, Ana de Almeida y Luís Nunes en [*Data in Brief*, 22 (2019), 41-49](https://doi.org/10.1016/j.dib.2018.11.126), con licencia CC BY 4.0. La descripción de cada columna está en la página de Kaggle; el objetivo es `is_canceled`.

El archivo ya está limpio: la fecha de llegada viene armada en `arrival_date`, el texto `"NULL"` de `country`, `agent` y `company` es un nulo, y se quitaron 180 reservas sin huéspedes y 2 con una tarifa imposible. Las filas idénticas se conservan: el dataset no trae identificador (`id_reserva` es el número de fila del original), y los autores dicen que cada fila es una reserva.

## Cómo se trabaja

Todo corre desde la carpeta `starter/`, con MLflow en el puerto 5050:

```
cd laboratorios/semana-15-sesion-02/starter
```

Son seis etapas. En cada una completas los `TODO` del archivo que dice la tabla, corres el script y después `python comprobar.py`. Pasas a la siguiente etapa cuando la tuya dice `OK`: cada script lee lo que dejó el anterior. Los scripts corren sin resolver; la salida de la primera corrida es parte del laboratorio.

| Etapa | Integra | Archivos | `TODO` |
|---|---|---|---|
| 1. El warehouse | Semanas 5 y 11 | `cargar.py` | 1 y 2 |
| 2. Entrenar y elegir | Semanas 9 a 11 | `entrenar.py`, `hotel.py` | 3 a 5 |
| 3. Registrar | Semanas 11 y 13 | `registrar.py` | 6 y 7 |
| 4. Puntuar la semana | Semana 12 | `puntuar_semana.py`, `test_puntuar_semana.py` | 8 a 10 |
| 5. Monitorear y decidir | Semanas 13 a 15 | `monitorear.py` | 11, y dos pasos sin `TODO` |
| 6. Comunicar | Semana 14 | este README | |

`hotel.py` es lo que comparten todas las etapas: las columnas del modelo, la preparación, los costos y `leer(periodo)`, que trae un período desde DuckDB.

## Etapa 1: el warehouse

`cargar.py` crea `hotel.duckdb` con la tabla `reservas` y la vista `reservas_modelo`, que agrega el período de cada reserva: entrenamiento hasta 2016, validación de enero a abril de 2017 y producción de mayo a agosto de 2017. El período de producción hace de "el futuro": el modelo no lo ve hasta la Etapa 5.

```
python cargar.py
```

- [x] Corrí `cargar.py` sin resolver y leí el período provisional.
- [x] TODO 1: el período sale de `arrival_date`.
- [x] TODO 2: el resumen por período muestra reservas, tasa de cancelación y fechas.
- [x] `comprobar.py` dice `Etapa 1: OK`.

**Respuesta 1 (TODO 1 y 2):** con el período provisional, ¿desde qué fecha empezaba la validación? Si el modelo se usa por primera vez en enero de 2017, ¿qué sabría al entrenar que ese día todavía no existe?

Con el período provisional (`id_reserva % 5 = 0`), la validación empezaba el **`2015-07-01`** y se mezclaba con el entrenamiento hasta el `2017-04-30` (77.615 filas en entrenamiento y 19.416 en validación, ambas con tasa `0,363`). Si el modelo se usara por primera vez en enero de 2017, el entrenamiento ya habría visto cancelaciones, tarifas y patrones de **enero a abril de 2017** (fuga temporal del futuro). Tras corregir el TODO 1 por `arrival_date`: entrenamiento `2015-07-01` a `2016-12-31` (78.589 reservas, tasa `0,362`), validación `2017-01-01` a `2017-04-30` (18.442 reservas, tasa `0,365`) y producción `2017-05-01` a `2017-08-31` (22.177 reservas, tasa `0,406`).

## Etapa 2: entrenar y elegir

`entrenar.py` entrena una regresión logística (la línea base) y un bosque aleatorio, elige el umbral de cada uno por costo en validación y deja las dos corridas en el experimento `cancelaciones-hotel` de MLflow.

```
python entrenar.py
```

- [x] TODO 3: `mejor_umbral` devuelve el umbral de menor costo.
- [x] TODO 4: cada corrida guarda sus métricas y el pipeline como artefacto `modelo`.
- [x] Corrí `entrenar.py` y leí el costo de los dos modelos.
- [x] TODO 5 (`hotel.py`): quité la columna que no se conoce al puntuar, y volví a correr `entrenar.py`.
- [x] `comprobar.py` dice `Etapa 2: OK`.

**Respuesta 2 (antes del TODO 5):** costo 0 y recall 1.0 en los dos modelos. ¿Qué columna lo explica? ¿Qué día se conoce su valor?

Lo explica la columna **`reservation_status`** (`Canceled`, `Check-Out`, `No-Show`), que revela directamente la etiqueta objetivo `is_canceled` (en la primera corrida tanto `linea-base` como `bosque` dieron costo `0` euros, recall `1,0` y precisión `1,0`). Su valor final solo se conoce el día en que la reserva efectivamente se cancela o el huésped hace *check-out* / *no-show* (`reservation_status_date`), nunca el lunes previo al puntuar llegadas futuras.

**Respuesta 3 (después del TODO 5):** ¿qué modelo gana, con qué umbral y qué costo? ¿Cuánto ahorra, en euros y en porcentaje, frente a no sobrevender nunca?

Sin `reservation_status`, gana el **`bosque`** (`RandomForestClassifier`) con umbral **`0,50`** (`0.5`), costo en validación de **`421.900` euros** (recall `0,5806`, precisión `0,8487`), frente a `linea-base` (`444.100` euros con umbral `0,55`, recall `0,4963`, precisión `0,8645`) y frente a no sobrevender nunca (`673.600` euros). El ahorro del bosque frente a no sobrevender es de **`251.700` euros**, equivalente al **`37,4 %`** (`37,37 %`).

## Etapa 3: registrar

`registrar.py` toma la corrida más barata de la última ejecución de `entrenar.py`, la registra como una versión nueva de `cancelaciones-hotel` con su umbral como etiqueta y le pone el alias `produccion`.

```
python registrar.py
```

- [x] TODO 6: las corridas quedan ordenadas por `metrics.costo_validacion`.
- [x] TODO 7: la versión nueva tiene el alias `produccion`.
- [x] Vi la versión, su etiqueta `umbral` y su corrida en la pestaña **Models** de MLflow.
- [x] `comprobar.py` dice `Etapa 3: OK`.

**Respuesta 4:** en MLflow, el experimento tiene también las corridas con costo 0. ¿Por qué `registrar.py` no eligió una de ellas? Si alguien pregunta dentro de un mes con qué columnas se entrenó el modelo de `produccion`, ¿dónde lo ves?

`registrar.py` filtra primero por el valor máximo de `params.ejecucion` (`2026-12-12 14:32:02`), de modo que solo compara las dos corridas de la última ejecución válida (sin `reservation_status`) y selecciona el `bosque` (`run_id = 9cccf9e580454d5da5a89c469f2522e5`, costo `421.900`, registrado como versión `1` de `cancelaciones-hotel` con alias `produccion` y etiqueta `umbral=0.5`), ignorando las corridas anteriores con fuga. Si alguien pregunta dentro de un mes con qué columnas se entrenó, en la versión `1` de `cancelaciones-hotel` se sigue el enlace a su `run_id` y se consulta el parámetro `params.columnas` de esa corrida en MLflow.

## Etapa 4: puntuar la semana

`puntuar_semana.py` carga la versión `produccion` y su umbral desde el registro, trae de DuckDB las llegadas de la semana y escribe `semana_<lunes>.csv`, con la versión que puntuó cada reserva.

```
python puntuar_semana.py 2017-08-07
pytest -v
```

- [x] TODO 8: la consulta trae las llegadas del lunes al domingo.
- [x] TODO 9: `puntuar` devuelve las cinco columnas del docstring.
- [x] TODO 10: `test_sobrevender_sigue_al_umbral` tiene sus `assert`, y `pytest -v` pasa.
- [x] `comprobar.py` dice `Etapa 4: OK`.

**Respuesta 5:** ¿cuántas llegadas tiene la semana del 7 de agosto y cuántas se sobrevenden? Esta decisión se toma en lote, el lunes. ¿Qué tendría que pasar en el hotel para que hiciera falta puntuar cada reserva en línea, al momento de hacerla?

La semana del `2017-08-07` (lunes 7 al domingo 13 de agosto, en `semana_2017-08-07.csv`) tiene **`1.089` llegadas** y la versión `1` (umbral `0,5`) marca **`236` para sobrevender** (`21,7 %`). Haría falta puntuar en línea al momento de reservar si el hotel quisiera reaccionar en segundos durante el proceso de compra —por ejemplo, exigir depósito no reembolsable, ofrecer tarifa dinámica o bloquear inventario de inmediato según el riesgo de cancelación del cliente antes de confirmar la reserva.

**Respuesta 6 (TODO 10):** antes de escribir los `assert`, ¿qué decía `pytest` de `test_sobrevender_sigue_al_umbral`? ¿Por qué eso no prueba nada?

Antes de añadir los `assert`, `pytest` reportaba `test_sobrevender_sigue_al_umbral PASSED` (mientras las otras dos pruebas fallaban), incluso cuando `puntuar` devolvía siempre `sobrevender = False`. No prueba nada porque una función de prueba sin `assert` únicamente comprueba que el código no lanzó una excepción, pero acepta cualquier resultado incorrecto sin verificar el comportamiento del umbral.

## Etapa 5: monitorear y decidir

`monitorear.py` puntúa las reservas de mayo a agosto de 2017 con la versión `produccion` y arma, mes por mes, el recall, el costo con y sin modelo, el PSI de `lead_time` contra el entrenamiento y una decisión. Después, la tasa de reubicación de los huéspedes de Portugal y del resto. El criterio está en las constantes del principio del archivo.

```
python monitorear.py
```

- [x] TODO 11: `psi`, la misma función de la Semana 14, Sesión 1.
- [x] `con_decision`, sin `TODO`: sigue el docstring.
- [x] `reubicados_por_grupo`, sin `TODO`: sigue el docstring.
- [x] `comprobar.py` dice `Etapa 5: OK`.

**Respuesta 7:** ¿qué meses dicen `ajustar`, y por cuál de las dos condiciones cada uno? ¿Algún mes dice `retirar`? ¿Qué significa eso en euros?

Con recall de validación `0,5806` (umbral de caída `0,85 × 0,5806 = 0,4935`) y `UMBRAL_PSI = 0,25`:
- **`2017-05`** (`mantener`): recall `0,586`, PSI `0,162`, costo `159.300 €` vs `276.200 €` sin modelo (ahorra `116.900 €`).
- **`2017-06`** (`mantener`): recall `0,596`, PSI `0,234`, costo `151.400 €` vs `243.800 €` sin modelo (ahorra `92.400 €`).
- **`2017-07`** (**`ajustar`**): incumple **ambas** condiciones (`psi_lead_time = 0,308 > 0,25` y `recall = 0,473 < 0,4935`); costo `167.800 €` vs `198.400 €` (ahorra `30.600 €`).
- **`2017-08`** (**`ajustar`**): incumple la condición de **recall** (`0,436 < 0,4935`), mientras `psi_lead_time = 0,227` queda bajo `0,25`; costo `147.200 €` vs `181.400 €` (ahorra `34.200 €`).
**Ningún mes dice `retirar`**, porque en todos los meses el modelo sigue costando menos que no usarlo: entre mayo y agosto ahorró **`274.100 €`** acumulados (`625.700 €` frente a `899.800 €`), aunque el ahorro mensual cayó a menos de un tercio en julio–agosto (`30.600 €` y `34.200 €` frente a `116.900 €` y `92.400 €` en mayo–junio).

**Respuesta 8:** el PSI compara cada mes contra todo el entrenamiento, que incluye eneros y febreros. ¿El PSI de julio mide deriva, o mide el verano? ¿Contra qué referencia compararías julio de 2017?

Mide sobre todo **estacionalidad de verano** (en julio la gente reserva con mayor anticipación `lead_time` que en invierno), mezclada con cualquier cambio real de comportamiento. Para aislar la verdadera deriva frente al efecto estacional, compararía **julio de 2017 contra los julios del entrenamiento (julio de 2015 y julio de 2016)** (o contra el mismo trimestre estival de años anteriores).

**Respuesta 9:** ¿qué meses salen para revisar? De cada 100 huéspedes de Portugal que llegaron en julio, ¿a cuántos se reubicó? ¿Y del resto? `country` es una columna del modelo: ¿la dejarías? ¿Qué necesitas saber para decidirlo, y quién decide?

Salen con `revisar = True` **`2017-07`** y **`2017-08`** (en mayo y junio Portugal tuvo menor tasa de reubicación que el resto: `4,4 %` vs `6,7 %` y `4,9 %` vs `9,0 %`). En **julio de 2017**, de cada 100 huéspedes que llegaron, se reubicó a **`12,8`** huéspedes de **Portugal** (`578` llegadas, tasa `0,128`) frente a **`8,8`** del **resto** (`2.748` llegadas, tasa `0,088`); en agosto fue `9,6` vs `6,5`. No quitaría ni dejaría `country` a ciegas: primero evaluaría cuánto sube el costo operativo si se elimina o se recalibra el umbral por grupo (y si la brecha viene de cambios recientes en cancelaciones locales en verano o de datos desactualizados de 2015–2016). La decisión corresponde conjuntamente a la **gerencia del hotel (ingresos y atención al cliente)** y **cumplimiento/legal** junto con el equipo técnico, sabiendo el impacto en euros, la reputación con el mercado local portugués y las normas de no discriminación por nacionalidad.

## Etapa 6: comunicar

Con los números de `monitoreo.csv` y `reubicados.csv`, escribe lo que le dirías el 1 de septiembre de 2017 a la gerencia del hotel, que decide si el modelo sigue.

**El título (la conclusión, en una oración):**

El sistema de sobreventa ahorró 274.100 euros entre mayo y agosto de 2017 y debe continuar operando, pero requiere recalibración inmediata por su pérdida de eficiencia y el exceso de reubicaciones a huéspedes locales en verano.

**El número que la sostiene, en euros, con su supuesto:**

Entre mayo y agosto el sistema redujo los costos de habitaciones vacías y reubicaciones de 899.800 a 625.700 euros (**274.100 euros de ahorro neto**, 30,5 %), pero el ahorro mensual cayó de 116.900 euros en mayo y 92.400 en junio a 30.600 en julio y 34.200 en agosto; todas las cifras asumen 200 euros por huésped reubicado y 100 euros por habitación vacía.

**La limitación que tienen que conocer:**

El sistema sigue entrenado con reservas hasta diciembre de 2016 y en julio–agosto reubicó a 12,8 y 9,6 de cada 100 huéspedes de Portugal que sí llegaron frente a 8,8 y 6,5 de cada 100 visitantes extranjeros, lo que implica riesgo de reputación en el mercado local y no contempla aún costos indirectos de imagen ni estacionalidad reciente.

**El pedido (qué decisión necesitas de ellos):**

Solicitamos autorización esta semana para reentrenar y recalibrar la herramienta incorporando los datos de enero a agosto de 2017 y definir junto con atención al cliente y legal si se mantiene o ajusta el uso del país de origen antes de la siguiente temporada.

## Checklist final

- [x] `python comprobar.py` dice `OK` en las cinco etapas.
- [x] `pytest -v` pasa.
- [x] Las nueve respuestas y la Etapa 6 están escritas, con sus números.
- [ ] Hiciste commit y push de `starter/` y de este README a tu fork (`hotel.duckdb` y el registro de MLflow no se suben). *(Commit local realizado; `git push` queda pendiente hasta autorización expresa del usuario.)*

**Si terminas antes:** agrega `assigned_room_type` a `CATEGORICAS`, vuelve a correr `entrenar.py` y compara el costo. ¿Cuándo se conoce el tipo de habitación asignada? ¿La usarías para puntuar la semana?

En un experimento aislado en memoria (sin alterar `hotel.py` ni el modelo registrado en producción), agregar `assigned_room_type` redujo el costo de validación de `444.100` a `441.200` euros en la línea base (umbral `0,55`) y de `421.900` a `419.200` euros en el bosque (umbral `0,45`). Sin embargo, `assigned_room_type` puede cambiar respecto a `reserved_room_type` recién en el *check-in* por disponibilidad u *upgrades* del huésped que efectivamente llegó; introducirla implica **fuga de información** (*data leakage*) porque las reservas canceladas no reciben cambios de habitación en el *check-in*, por lo que **no** debe usarse para puntuar las llegadas del lunes.
