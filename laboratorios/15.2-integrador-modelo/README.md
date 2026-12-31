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
| Producción | Mayo a agosto de 2017 | Representa el futuro. No se usa hasta el paso de monitoreo |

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

Si sale un costo de 0 euros y un recall de 1, algo está mal: ningún modelo acierta siempre.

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

## Caso de práctica

Este caso es para prepararte para el examen. Junta todo el curso, sobre todo las clases 08.2 a 15.1. Las respuestas no están en el repositorio: resuélvelo primero por tu cuenta y después lo revisamos en clase.

Rueda Crédito es una empresa inventada. Sus cifras también.

### La empresa

Rueda Crédito financia motos en 60 tiendas de Ecuador y Colombia. El cliente elige la moto, llena una solicitud y espera la respuesta en la tienda. El servicio tiene 300 milisegundos para responder.

Un **impago** es un cliente que dejó de pagar durante los seis primeros meses. El modelo estima la probabilidad de impago. Si es igual o mayor que el umbral, la solicitud se rechaza.

Aprobar a alguien que no paga cuesta 900 dólares. Rechazar a alguien que sí iba a pagar cuesta 150, que es la ganancia que se pierde.

Antes del modelo se usaba una **regla**: rechazar a quien gana menos de 500 dólares o lleva menos de seis meses en su trabajo. Si el modelo se apaga, vuelve la regla.

### Los datos

Hay 400 000 créditos aprobados entre 2022 y 2025, y el 10% terminó en impago. De las solicitudes rechazadas no se sabe qué habría pasado.

| Cuándo se conoce | Columnas |
|---|---|
| Al llenar la solicitud | Ingreso, tipo de trabajo, meses en el trabajo, historial de compras en la tienda, edad, ciudad, tienda, marca y precio de la moto, cuota mensual, monto de entrada |
| Después de aprobar | Días de atraso, llamadas de cobranza, valor al que se revendió la moto |

### Los modelos

Se entrenaron con los créditos de 2022 a 2024 y se probaron con 10 000 créditos de 2025: 1000 impagos y 9000 buenos pagadores. El costo es por solicitud y cuenta los dos errores.

| Modelo | Costo en entrenamiento | Costo en prueba | Tiempo de respuesta |
|---|---|---|---|
| Aprobar a todos | 90.0 | 90.0 | |
| Regla | 82.0 | 81.0 | Menos de 1 ms |
| Regresión logística | 58.0 | 59.0 | 3 ms |
| Árbol sin límite | 0.0 | 85.0 | 1 ms |
| Bosque aleatorio | 12.0 | 55.0 | 40 ms |
| Gradient boosting | 50.0 | 52.8 | 5 ms |
| Red neuronal | 48.0 | 54.0 | 4 ms |
| LLM con 20 ejemplos en el prompt | | 61.0, con 300 solicitudes | 2100 ms |

Esto pasa con el gradient boosting en las 10 000 solicitudes de prueba, según el umbral:

| Umbral | Impagos rechazados | Impagos aprobados | Buenos rechazados | Buenos aprobados |
|---|---|---|---|---|
| 0.10 | 850 | 150 | 3600 | 5400 |
| 0.15 | 730 | 270 | 1900 | 7100 |
| 0.20 | 600 | 400 | 1200 | 7800 |
| 0.30 | 380 | 620 | 500 | 8500 |
| 0.50 | 140 | 860 | 90 | 8910 |
| Regla | 350 | 650 | 1500 | 7500 |

### En producción

El servicio corre en tres réplicas. Cada una carga, al arrancar, la versión que tiene el alias `champion` en MLflow. Cada respuesta se guarda con un identificador, los datos que llegaron, la versión del modelo y la decisión.

Un impago se confirma cuando pasan seis meses. Por eso un mes está maduro seis meses después de terminar. Para medir los dos errores en producción, la empresa aprueba al azar una pequeña parte de las solicitudes que el modelo rechazaría.

## Preguntas

**1.** En 900 solicitudes el ingreso es 0. El ingreso más bajo de los demás es 180. Las tiendas confirman que escriben 0 cuando el cliente no quiere decirlo. ¿Qué haces?

- A) Lo lleno con la mediana del entrenamiento, y agrego una columna que lo marca.
- B) Lo cambio por 180, que es el ingreso más bajo que existe.
- C) Lo dejo en 0, porque el modelo puede aprender por su cuenta que ese valor es raro.
- D) Quito esas 900 solicitudes, porque son pocas.

**2.** Alguien cambia cada tienda por su porcentaje de impago, calculado con todos los créditos de 2022 a 2025. Después separa 2025 para probar, y el costo baja 18%. ¿Cómo repites la prueba sin fuga?

- A) Uso los créditos de 2022 a 2024 para esas filas, contando la propia fila, y los de 2025 para la prueba.
- B) Uso los créditos de todos los años, y calculo la escala solo con el entrenamiento.
- C) Quito las tiendas con pocos créditos, que son las que hacen bajar el costo.
- D) Cada fila usa los créditos anteriores que ya estaban confirmados, y 2025 usa el porcentaje de 2022 a 2024.

**3.** La empresa empieza a recuperar y revender las motos, y aprobar a alguien que no paga pasa a costar 500 dólares. Rechazar a un buen pagador sigue costando 150. ¿Qué umbral conviene ahora?

- A) 0.10
- B) 0.15
- C) 0.20
- D) 0.30

**4.** Usas el umbral 0.15. Un positivo es una solicitud que el modelo rechaza. ¿Cuáles son la precisión y el recall?

- A) Precisión de 73% y recall de 27.8%.
- B) Precisión de 78.3% y recall de 73%.
- C) Precisión de 27.8% y recall de 78.9%.
- D) Precisión de 27.8% y recall de 73%.

**5.** Un compañero propone el umbral 0.50 porque tiene la mejor exactitud de la tabla. ¿Qué le muestras?

- A) Que acierta 90.5% y tiene razón, porque aprobar a todos acierta 90%.
- B) Que acierta 90.5%, pero cuesta 787 500 dólares, y el de 0.15 cuesta 528 000.
- C) Que su exactitud es de 89.1%, menor que la de aprobar a todos.
- D) Que la exactitud del 0.15 es más alta, si se cuentan solo los clientes que no pagaron.

**6.** Vas a presentar el cambio de la regla al modelo con umbral 0.15. ¿Qué le dices a la gerencia?

- A) Que el costo baja de 810 000 a 528 000 dólares por cada 10 000 solicitudes, y que el rechazo de buenos pagadores sube de 16.7% a 21.1%.
- B) Que el costo baja de 810 000 a 528 000 dólares por cada 10 000 solicitudes, y que el rechazo de buenos pagadores baja de 21.1% a 16.7%.
- C) Que el recall sube de 35% a 73%, y que la precisión es de 27.8%.
- D) Que los impagos aprobados bajan de 650 a 270, y dejo lo demás para el informe técnico.

**7.** El próximo año la empresa abre en Perú, y no tiene ningún crédito de ese país. ¿Cómo estimas qué tan bien va a funcionar el modelo ahí?

- A) Mezclo los dos países al azar, y mido con el 20% de los créditos.
- B) Entreno con los años anteriores, y mido con los últimos meses de los dos países.
- C) Entreno con un país y mido en el otro, para ver cuánto empeora en un lugar que no vio.
- D) Uso el costo de 52.8 de la tabla, porque se midió con créditos nuevos.

**8.** Un gerente quiere usar el LLM, porque explica cada decisión con un texto. ¿Qué le respondes?

- A) Que cuesta 61, menos que la regla, y que podemos publicarlo mientras lo hacemos más rápido.
- B) Que tarda siete veces más de lo permitido, y que se midió con otras solicitudes.
- C) Que con más ejemplos en el prompt va a costar menos que el boosting.
- D) Que su explicación demuestra por qué decidió, y que eso vale más que el tiempo.

**9.** El modelo usa el historial de compras del cliente, que se actualiza una vez al día, y los datos de la solicitud, que se llenan en la tienda. ¿Cómo organizas el cálculo?

- A) Calculo cada noche la probabilidad de todos los clientes, y la leo en la tienda.
- B) Calculo todo cuando llega la solicitud, también el historial.
- C) Calculo la probabilidad cada minuto para las solicitudes que estén abiertas.
- D) Calculo el historial cada noche, y la probabilidad cuando llega la solicitud.

**10.** El modelo nuevo rechaza a demasiada gente. Mueves el alias `champion` a la versión anterior. ¿Qué falta para que el cambio llegue a todas las tiendas?

- A) Reiniciar las tres réplicas, y comprobar qué versión responde cada una.
- B) Reiniciar la réplica que tiene más rechazos.
- C) Borrar la versión nueva de MLflow.
- D) Nada, porque las réplicas leen el alias cada vez que llega una solicitud.

**11.** Una persona puede pedir varios créditos, y cada solicitud se puede calcular varias veces antes de decidir. ¿Cómo unes un impago con la predicción que lo aprobó?

- A) Con la cédula, y tomo la primera predicción de esa persona.
- B) Con el identificador de la predicción final, que se guarda junto con el crédito.
- C) Con la fecha, y tomo la predicción más cercana al día del crédito.
- D) Con la tienda y el mes, y comparo los totales.

**12.** El modelo rechaza cerca del 22% de las solicitudes. En los primeros diez días de junio rechazó el 7%. El servicio responde rápido, y el PSI de cada columna es bajo. ¿Qué revisas primero?

- A) Los impagos de junio, para saber si el modelo se equivoca más.
- B) La memoria de las tres réplicas, que puede estar llena.
- C) La versión del modelo, el umbral y el código que calcula las columnas.
- D) Nada, porque el PSI es bajo y eso dice que todo está bien.

**13.** De las solicitudes a las que el modelo les da entre 10% y 15% de riesgo, antes no pagaba el 12%, y ahora no paga el 21%. El PSI de las columnas es bajo. ¿Qué está pasando?

- A) Están llegando clientes distintos, y hay que cambiar la escala de las columnas.
- B) El modelo sigue calibrado, porque el PSI no cambió.
- C) El modelo ya no separa a los clientes en ningún grupo.
- D) En ese grupo el riesgo real es mayor que el que dice el modelo.

**14.** En todo el país, el modelo rechaza al 21% de los buenos pagadores. La empresa revisa una ciudad si ahí rechaza a más de 1.5 veces ese porcentaje, y si tiene por lo menos 200 buenos pagadores. En Loja son 1500 y rechaza al 35%. En Galápagos son 22 y rechaza al 45%. En Manta son 2100 y rechaza al 24%. ¿Qué ciudades se revisan?

- A) Loja y Galápagos.
- B) Loja y Manta.
- C) Solo Loja.
- D) Las tres.

**15.** El criterio de retirada dice: "Si el modelo cuesta más de 81 dólares por solicitud en dos meses maduros seguidos, el equipo de datos lo apaga y avisa a Riesgo". ¿Qué le falta?

- A) Desde qué costo se apaga, y con cuáles de los meses se tiene que medir.
- B) Qué se usa mientras está apagado, y cuándo se vuelve a encender.
- C) Quién lo apaga, y a quién se le avisa.
- D) Cuántos meses seguidos tiene que pasar.

## Entrega

- `caso-practica.md`, con la letra que elegiste en cada una de las 15 preguntas y una línea que diga por qué.
- La carpeta `playa/` con tu código, `decision.md`, `monitoreo.csv` y `costo.png`. El archivo `playa.duckdb` no se sube. Hoy vence el [PSet 4](../../psets/pset-04/README.md).
