# Semana 14, Sesión 1: Monitoreo en producción II: deriva de datos y deriva conceptual

> Objetivo de la sesión: distinguir deriva de datos de deriva conceptual en el modelo de tu proyecto, y diseñar una alerta que detecte cuál de las dos lo está degradando.

**Lectura previa de esta sesión:** ["Data Drift vs. Concept Drift and Why Monitoring for Them is Important"](https://medium.com/whylabs/data-drift-vs-concept-drift-and-why-monitoring-for-them-is-important-a68c08b141f0), WhyLabs.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 9: Continual Learning and Test in Production.

## Requisitos antes de esta sesión

Nada nuevo que instalar. El Ejercicio 1 es un notebook (simula la deriva y elige el umbral); el Ejercicio 2, un script del servicio (la alerta queda ahí, corriendo con cada predicción).

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué es la deriva de datos y qué es la deriva conceptual? Da un ejemplo de cada una.**

- **Deriva de datos (*data drift*):** cambia la distribución estadística de las variables de entrada `P(X)` sin que cambie la regla que relaciona entradas y salida. Ejemplo: una semana de feriado en la que se cuadruplica la proporción de viajes desde/hacia el aeropuerto JFK (cambian `distancia_km` y `zona_origen`).
- **Deriva conceptual (*concept drift*):** cambia la relación real entre las entradas y el objetivo `P(y|X)`, incluso si las entradas llegan con la misma distribución. Ejemplo: la ciudad aumenta 20 % la tarifa del taxímetro para viajes sin tarifa fija; los mismos viajes ahora cuestan más.

**¿Por qué el artículo dice que hay que monitorear las dos, y no solo el desempeño del modelo?**

Porque el desempeño real depende de etiquetas que a menudo llegan con demora o solo parcialmente, mientras que la deriva de datos se mide de inmediato sobre el tráfico entrante como señal temprana. A su vez, vigilar solo las entradas no detecta la deriva conceptual (como el alza de tarifa), que exige medir desempeño con la verdad real; combinar ambas permite diagnosticar qué cambió y elegir la acción adecuada (criterio alineado con WhyLabs).

## Pregunta de apertura

Desde el 16 de noviembre, el modelo de la tarifa se equivoca casi cuatro veces más que en prueba. Los viajes que recibe son del mismo tipo que los de octubre: las mismas zonas, las mismas distancias, las mismas horas. ¿Qué cambió, entonces? ¿Lo hubieras detectado mirando solo los viajes que llegan?

Cambió la relación entre características y tarifa (`P(y|X)`): es una **deriva conceptual** (por ejemplo, un incremento de la tarifa por taxímetro). Mirando solo los viajes que llegan (`P(X)`) no se detecta porque su distribución de zonas, distancias y horas siguió igual que en octubre.

## Ejercicio 1: ¿deriva de datos o deriva conceptual?

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`ejercicio1_deriva.ipynb`](./starter/ejercicio1/ejercicio1_deriva.ipynb) entrena la versión 1 del modelo de la tarifa y simula semanas de 300 viajes: semanas normales, semanas de feriado con más viajes al aeropuerto (deriva de datos) y semanas con un aumento de la tarifa por taxímetro (deriva conceptual). Para cada una mide el PSI de dos features contra los viajes de entrenamiento y el MAE del modelo. Los 4 `TODO`: la fórmula del PSI, medir 200 semanas normales, y las dos derivas simuladas.

Corre todas las celdas antes de tocar nada (**Run All**).

**Respuesta 1 (TODO 1 y 2):** antes de medir las semanas normales, ¿qué PSI esperas para una semana en la que nada cambió? Después de medirlas: ¿cuál fue el máximo en 200 semanas?

*Hipótesis previa:* con 300 viajes por semana, aunque nada cambie, el ruido muestral produce un PSI pequeño pero mayor que cero (alrededor de 0,03–0,06). *Resultado observado en 200 semanas normales:* el PSI medio fue `0,0497` en distancia y `0,0354` en zona; el percentil 95 fue `0,0923` y `0,0795`, y el **máximo** en 200 semanas fue **`0,1214`** en distancia y **`0,1091`** en zona (MAE medio `1,1639`, máximo `1,3164`).

**Respuesta 2 (TODO 3 y 4):** antes de correr, ¿qué esperas que pase con el PSI y con el MAE en la semana de feriado? ¿Y en la semana del aumento?

*Hipótesis previa:* en la semana de feriado el PSI subirá con claridad porque cambian zonas y distancias, mientras el MAE no debería explotar (incluso puede bajar por la tarifa fija JFK–Manhattan). En la semana del aumento del 20 %, el PSI debería permanecer en rango normal porque los viajes son los mismos, pero el MAE crecerá con fuerza. *Resultado observado (semilla 1):* feriado peso 4 dio PSI distancia `0,1887`, PSI zona `0,1964` y MAE `0,9694`; aumento 20 % dio PSI distancia `0,0767`, PSI zona `0,0615` y MAE `4,1638`.

**Respuesta 3 (Paso 4):** en la semana de feriado con peso 8, el PSI es más de diez veces el de una semana normal. ¿Empeoró el modelo? ¿Por qué?

No empeoró: con peso 8 el PSI promedió `0,5422` en distancia y `0,4193` en zona (más de diez veces la media normal), pero el **MAE bajó a `0,9440`** frente a `1,1919` en semanas normales. Ocurre porque los viajes hacia/desde JFK Airport suelen caer en la regla de tarifa fija JFK–Manhattan (`es_tarifa_fija == 1`), que el modelo predice con muy poco error. Esto demuestra que una deriva de datos fuerte no implica automáticamente pérdida de precisión.

**Respuesta 4 (Paso 5):** ¿qué umbral de PSI elegirías para la alerta, y con qué dos números de la tabla lo justificas?

Elegiría **`0,15`**: en la tabla del Paso 5 produce **`0,000` (0 %)** de falsas alarmas sobre las 200 semanas normales y **`0,975` (97,5 %)** de detección en las 200 semanas de feriado ×4 (frente a `0,10` que genera `4,0 %` de falsas alarmas, o `0,20` cuya detección cae a `71,5 %`).

**Lo que mostró la simulación:**

| Escenario | PSI de distancia | PSI de zona | MAE |
|---|---:|---:|---:|
| Semanas normales (máximo de 200) | 0,1214 | 0,1091 | 1,3164 |
| Feriado, aeropuerto ×4 (semilla 1 / media de 10) | 0,1887 / 0,2211 | 0,1964 / 0,1965 | 0,9694 / 1,0441 |
| Aumento de 20% (semilla 1 / media de 10) | 0,0767 / 0,0456 | 0,0615 / 0,0426 | 4,1638 / 4,0505 |

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Pendiente de la votación individual en clase. Las opciones A–D no están en el enunciado.

**Tu razonamiento:**

Pendiente del enunciado y de la opción elegida en clase.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Pendiente de discusión en pareja.

## Ejercicio 2: la alerta, en el servicio

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El servicio de la tarifa de la sesión pasada tiene ahora una ruta `/deriva`. [`deriva.py`](./starter/ejercicio2/deriva.py) trae `MonitorDeDeriva`: guarda los últimos 300 viajes que recibió el servicio y calcula el PSI de `distancia_km` y de `zona_origen` contra la referencia que guarda `entrenar.py` (`referencia_deriva.json`), con el umbral de 0.15. Los pasos 1 a 3 tienen `TODO` (las proporciones numéricas, las categóricas y el PSI); los pasos 4 (guardar solo los últimos viajes) y 5 (el estado, con la alerta) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`. Después:

```
python entrenar.py
python simular_semanas.py
```

[`simular_semanas.py`](./starter/ejercicio2/simular_semanas.py) manda al servicio una semana normal, una de feriado y una del aumento, y muestra `/deriva` después de cada una (no lo modifiques).

**Respuesta 1:** ¿qué dijo `/deriva` después de cada semana? ¿Alguna alerta te sorprendió, o te faltó?

- Semana normal: `{'viajes_en_ventana': 300, 'psi': {'distancia_km': 0.0534, 'zona_origen': 0.0546}, 'alerta': False}`.
- Semana feriado: `{'viajes_en_ventana': 300, 'psi': {'distancia_km': 0.258, 'zona_origen': 0.2211}, 'alerta': True}`.
- Semana aumento: `{'viajes_en_ventana': 300, 'psi': {'distancia_km': 0.0578, 'zona_origen': 0.0477}, 'alerta': False}`.
No sorprende que la alerta salte en feriado y calle en la semana del aumento: el monitor mide únicamente cambios en las entradas (`P(X)`), por lo que falta una señal de desempeño para atrapar el aumento de tarifa.

**Respuesta 2:** la alerta del monitor no dijo nada en la semana del aumento, que es la que más empeora el modelo. ¿Qué alerta de la sesión pasada sí la habría visto, y por qué tarda más?

La alerta de **MAE semanal** sobre `predicciones.jsonl` unido con `cobros.csv` (`desempeno.py` de la Semana 13-02), donde el MAE saltó de ~1,18 a ~4,30 (3,67× la referencia). Tarda más porque exige esperar a que terminen los viajes y se consoliden los cobros reales, mientras que `/deriva` se actualiza en el momento de cada predicción.

**Respuesta 3:** escribe la regla que usaría el equipo para decidir, con las dos alertas (la de deriva de este ejercicio y la del MAE de la sesión pasada), si lo que pasa es deriva de datos, deriva conceptual o nada. ¿Qué haría en cada caso?

- **PSI normal y MAE normal:** operación estable; no intervenir.
- **PSI en alerta y MAE normal:** **deriva de datos inocua** (como el feriado); registrar el cambio de mezcla, vigilar cobertura en zonas nuevas y no reentrenar de urgencia.
- **PSI en alerta y MAE en alerta:** **deriva de datos dañina** (o combinada con cambio conceptual); inspeccionar los segmentos nuevos donde falla el modelo, recolectar datos representativos y reentrenar/evaluar una nueva versión.
- **PSI normal y MAE en alerta:** **deriva conceptual** (como el aumento de tarifa); confirmar el cambio de regla de negocio, recoger datos post-cambio y reentrenar (o ajustar temporalmente/retirar el modelo si el error supera el límite aceptable).

**Si terminas antes:** el monitor mira solo dos features. Inventa una semana con deriva de datos que este monitor no vería. ¿Empeoraría el modelo?

Una semana con la misma distribución de `distancia_km` y `zona_origen`, pero concentrada en la madrugada de fin de semana (cambiando `hora`, `es_fin_de_semana`, `es_hora_pico`) o con un cambio fuerte en `zona_destino` o `metodo_pago`. El monitor actual no dispararía alerta porque no vigila esas columnas; el modelo podría empeorar si los recargos horarios o rutas de destino poco representadas en entrenamiento se vuelven frecuentes.

## Ejercicio 3: la deriva de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md) y el servicio instrumentado de la sesión pasada. Esta vez no hay plantilla.

### Entregable 1: la simulación, en `monitoreo/`

Un notebook o un script que, con tus datos de prueba:

- mida el PSI de al menos dos de tus features en ventanas normales (del tamaño de lo que recibe tu servicio en un período), para saber cuánto se mueve sin que nada cambie;
- simule una deriva de datos y una deriva conceptual que tengan sentido en tu problema, y mida el PSI y tu métrica de la Semana 11 en cada una;
- elija el umbral de la alerta con esos números, y guarde la referencia que necesita el servicio.

### Entregable 2: la alerta, en el servicio

Un monitor de deriva en tu servicio (puedes adaptar `deriva.py`) con una ruta que diga el PSI de la ventana actual y si hay alerta, y una prueba en `servicio/test_api.py` que compruebe que la alerta se enciende con una ventana alejada de la referencia.

### Entregable 3: `docs/monitoreo.md`

Agrega la sección **Deriva**: la tabla de la simulación, el umbral elegido y por qué, y qué deriva no detecta tu alerta.

**En tu proyecto, ¿qué deriva de datos es la más probable, y empeoraría tu modelo? ¿Y qué deriva conceptual?**

- **Deriva de datos probable:** llegada de una nueva cohorte anual de financiamientos recientes (`antiguedad <= 2`) o mejora/cambio en la completitud de etiquetas de campo académico (`work_field_name`/`award_field_name`, reduciendo `"desconocido"`). En la simulación sobre la muestra funcional (`monitoreo/simular_deriva.py`), esa deriva dispara el PSI (`antiguedad` 0,6388, `afinidad_campo` 0,2076) y puede incluso mejorar la AP (0,3808) si aporta señal conocida, aunque empeoraría el modelo si introduce nuevas taxonomías desconocidas para el codificador.
- **Deriva conceptual probable:** cambio en las políticas de citación/financiamiento (por ejemplo, proyectos antiguos o interdisciplinarios que pasan a concentrar los vínculos confirmados). En la simulación, el PSI permanece igual que en ventanas normales (`0,1626` y `0,0101`), pero la AP cae de `0,2830` a `0,0454`. Detalles en [`docs/monitoreo.md`](../proyecto_aplicado/docs/monitoreo.md).

**Si tu alerta de deriva se enciende y tu métrica de desempeño no cambia, ¿qué haces?**

Confirmo que el cambio de entradas (`antiguedad` o `afinidad_campo`) corresponde a una variación real del catálogo (por ejemplo, nueva convocatoria o mayor cobertura de metadatos) y no a un fallo del pipeline de ingesta. Mientras la AP confirmada por curación y la tasa de recomendación se mantengan estables, documento el cambio sin retirar ni reentrenar de emergencia, pero mantengo vigilancia reforzada por si el desplazamiento anuncia un deterioro posterior.

## Antes de la próxima sesión

**Lectura:** ["How to Effectively Communicate Results to Stakeholders As a Data Scientist"](https://medium.com/@sahin.samia/how-to-effectively-communicate-results-to-stakeholders-as-a-data-scientist-711e88dd464f), Sahin Samia.

En las últimas cuatro sesiones construiste un servicio, un registro, métricas y alertas, con PSI, MAE, p95 y recall. ¿Qué cambia entre explicarle tu proyecto a otro científico de datos y a quien paga la factura? Escribe la primera oración que le dirías a cada uno.

Al científico de datos le importan las decisiones metodológicas, supuestos, validación y métricas técnicas que respaldan la robustez del sistema; a quien paga la factura le importa el impacto en dinero, riesgo operativo, tiempos y qué decisión concreta debe aprobar hoy.
- **A otro científico de datos:** «El servicio expone la versión 1 del modelo validado por grupos y monitorea latencia p95, deriva mediante PSI en ventana móvil y desempeño con madurez de etiquetas para separar fallos de datos de deriva conceptual.»
- **A quien paga la factura:** «El sistema detecta automáticamente cuándo las estimaciones pierden precisión antes de que generen pérdidas sostenidas, permitiendo decidir a tiempo si reentrenar o volver a la versión anterior.»
