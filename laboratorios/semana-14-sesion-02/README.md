# Semana 14, Sesión 2: Comunicación técnica y ejecutiva de los resultados

> Objetivo de la sesión: adaptar la presentación de los resultados y limitaciones de tu proyecto a una audiencia técnica y a una audiencia ejecutiva.

**Lectura previa de esta sesión:** ["How to Effectively Communicate Results to Stakeholders As a Data Scientist"](https://medium.com/@sahin.samia/how-to-effectively-communicate-results-to-stakeholders-as-a-data-scientist-711e88dd464f), Sahin Samia.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 11: The Human Side of Machine Learning.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Hoy se escribe más de lo que se programa: los dos scripts preparan los números y los gráficos, y el trabajo es decidir qué se dice a quién.

## Antes de empezar

A partir de la lectura previa:

**Según el artículo, ¿qué hay que saber de la audiencia antes de preparar la presentación? ¿Qué recomienda hacer con la jerga técnica?**

Antes de preparar la presentación hay que conocer el nivel técnico de la audiencia, qué decisión concreta debe tomar y qué métricas o riesgos le importan. Respecto a la jerga técnica, recomienda evitarla o traducirla al lenguaje de negocio (dinero, tiempo, clientes afectados, riesgo operativo) cuando la audiencia no es técnica, reservando algoritmos y métricas estadísticas para el público técnico o un apéndice (criterio alineado con el enfoque de Sahin Samia).

**¿Qué lugar le da el artículo a las limitaciones y a la incertidumbre de los resultados?**

Las trata como un componente indispensable para construir credibilidad: hay que hacer explícitos los supuestos, el tamaño y alcance de los datos y qué casos el modelo no cubre, explicando cómo esas incertidumbres afectan la decisión recomendada en lugar de ocultarlas.

## Pregunta de apertura

¿Qué cambia entre explicarle tu proyecto a otro científico de datos y a quien paga la factura? Escribe la primera oración que le dirías a cada uno.

- **Para un científico de datos:** «El bosque limitado v1 obtuvo AP 0,247 ± 0,018 en validación cruzada por publicación (vs. 0,200 de línea base) y cuenta con monitoreo en ventana móvil con umbral PSI 0,45.»
- **Para quien paga:** «La herramienta prioriza cada semana las 3 opciones de financiamiento más probables por publicación —elevando los aciertos en el top-3 de 20 % a 25,6 %— y está lista para un piloto sobre el catálogo completo.»

## Ejercicio 1: noviembre, para dos audiencias

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`tarifas_noviembre.csv`](./starter/ejercicio1/tarifas_noviembre.csv) tiene los 1156 viajes de noviembre del monitoreo de la Semana 13: la tarifa estimada por la versión 1, la cobrada y si el viaje tenía tarifa fija. [`graficos_tarifa.py`](./starter/ejercicio1/graficos_tarifa.py) calcula el resumen por semana y dibuja dos gráficos con los mismos datos, `grafico_tecnico.png` y `grafico_ejecutivo.png`. Los 3 `TODO`: el resumen, el gráfico técnico y el gráfico ejecutivo.

```
python graficos_tarifa.py
```

**Respuesta 1 (TODO 1):** el MAE pasó de 1.18 a 4.29. Antes de calcularlo: ¿qué número de la tabla le dirías a la gerente de operaciones, que nunca oyó hablar del MAE?

Le diría el porcentaje de pasajeros que pagaron más de 20 % por encima de la tarifa estimada (`pagan_20_mas`) y el sobrecobro medio en dólares (`diferencia`): en las dos primeras semanas solo `2,7 %` y `6,0 %` superaron ese margen (diferencia media `+$0,16` y `-$0,07`), pero en las semanas del `16/11` y `23/11` saltó a **`47,1 %`** y **`46,4 %`** (casi la mitad de los pasajeros pagó en promedio **`$4,23`** y **`$4,19`** más de lo prometido).

**Respuesta 2 (TODO 2 y 3):** los dos gráficos usan los mismos viajes. Haz una lista de todo lo que cambia entre uno y otro: la métrica, el título, la cantidad de series, los colores.

- **Métrica:** el técnico grafica MAE en USD por viaje; el ejecutivo grafica el % de pasajeros con cobro >20 % sobre la estimación.
- **Cantidad de series:** el técnico muestra dos series agrupadas (Taxímetro y Tarifa fija) más una línea horizontal de referencia (`MAE prueba = 1,17 USD`); el ejecutivo muestra una sola serie semanal.
- **Título:** el técnico describe qué se mide («MAE semanal en noviembre por tipo de tarifa (version 1)»); el ejecutivo declara directamente la conclusión de negocio («Desde el 16/11, casi la mitad de los pasajeros paga >20% sobre lo estimado»).
- **Colores y anotaciones:** el técnico diferencia categorías (azul/naranja + gris punteado con leyenda); el ejecutivo usa gris neutro en las semanas normales, rojo de alerta solo en las dos semanas afectadas y etiquetas numéricas sobre cada barra para lectura inmediata.

**Respuesta 3:** escribe las dos diapositivas. Cada una tiene un título que es una oración completa, el gráfico y como máximo cuatro líneas.

**Diapositiva técnica** (para el equipo de datos):

**El MAE de la versión 1 se cuadruplicó desde el 16/11 en viajes con taxímetro por deriva conceptual.**

![Gráfico técnico](./starter/ejercicio1/grafico_tecnico.png)

- Se midió el MAE semanal de los 1.156 viajes de noviembre desagregado entre taxímetro y tarifa fija frente a la referencia de prueba (USD 1,17).
- El error en tarifa fija permaneció estable (USD 0,22–0,44), mientras que en taxímetro saltó de USD 1,30–1,41 a USD 4,75 (`16/11`) y USD 4,62 (`23/11`), con diferencia media positiva de +USD 4,23 y +USD 4,19.
- Conclusión: la degradación es deriva conceptual concentrada en viajes de taxímetro y requiere reentrenar con cobros posteriores al 16/11.
- Limitación: el período analizado solo cubre dos semanas post-cambio (547 viajes), todavía insuficientes para validar estacionalidad de largo plazo.

**Diapositiva ejecutiva** (para la gerente de operaciones):

**Desde el 16 de noviembre, casi la mitad de los pasajeros paga más de 20 % sobre la tarifa estimada.**

![Gráfico ejecutivo](./starter/ejercicio1/grafico_ejecutivo.png)

- Tras el cambio de tarifa del taxímetro, los viajes con sobrecobro superior al 20 % subieron de 3–6 % a 47,1 % (`16/11`) y 46,4 % (`23/11`), con USD 4,20 extra en promedio por viaje.
- Esto multiplica por ocho la exposición a reclamos de pasajeros y daña la confianza en la cotización previa de la app.
- Recomendamos recalibrar el estimador con los viajes cobrados desde el 16/11 y mostrar un aviso temporal de tarifa sujeta a taxímetro.
- Necesitamos su aprobación hoy para activar el aviso en la app y autorizar el despliegue de la nueva versión la próxima semana.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Pendiente de la votación individual en clase. Las opciones A–D no están en el enunciado.

**Tu razonamiento:**

Pendiente del enunciado y de la opción elegida en clase.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Pendiente de discusión en pareja.

## Ejercicio 2: el fraude, en dólares

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). El reporte técnico de la Semana 13 decía que el recall de la semana del 16 cayó de 0.74 a 0.28. [`costos_fraude.py`](./starter/ejercicio2/costos_fraude.py) lo traduce a dólares con los costos de la Semana 11 (40 por fraude no detectado, 3 por revisar un pago legítimo). Los pasos 1 a 3 tienen `TODO`: los errores por semana, su costo y el costo de una semana normal. Los pasos 4 (la oración para la gerencia) y 5 (lo que cuesta un mes así) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python costos_fraude.py`.

**Respuesta 1:** ¿qué oración te dio el paso 4? ¿Qué le falta para que la gerente pueda decidir algo?

El paso 4 devolvió: *«La semana del 2026-11-16, el fraude que no detectamos y las revisiones costaron 2359 dolares, 2.7 veces una semana normal.»* (frente a un costo normal de USD 867 y una proyección mensual adicional de USD 5.968). Le falta qué está en juego si se mantiene un mes así, qué acción concreta recomienda el equipo, qué aprobación o recurso necesita de la gerencia y qué riesgo o supuesto sigue abierto (como la semana del 23/11 aún en maduración).

**Respuesta 2:** escribe el mensaje ejecutivo completo, en cinco oraciones como máximo: qué pasó, cuánto cuesta, qué recomiendan, qué necesitan y qué riesgo queda.

La semana del 16 de noviembre dejó pasar 55 pagos fraudulentos y elevó el costo de fraude y revisiones a USD 2.359, es decir, 2,7 veces una semana normal (USD 867). Si el detector continúa así durante un mes, perderíamos USD 5.968 adicionales respecto a la operación normal. Recomendamos activar de inmediato reglas temporales de revisión en los pagos de mayor riesgo mientras reentrenamos el sistema con los contracargos recientes. Necesitamos su aprobación hoy para reforzar temporalmente la capacidad de revisión manual durante las próximas dos semanas. Queda el riesgo de que la semana del 23 de noviembre —cuyos contracargos terminan de confirmarse el 20 de diciembre— muestre una pérdida similar y de que la cifra dependa del supuesto de USD 40 por fraude omitido.

**Respuesta 3:** el costo de 40 dólares por fraude no detectado es una suposición de la Semana 11. ¿Dónde lo dirías, en el mensaje ejecutivo o en el técnico? ¿Qué pasa con tu recomendación si el costo real fuera la mitad?

En el técnico se documenta como parámetro explícito del análisis de sensibilidad; en el ejecutivo debe mencionarse brevemente como supuesto clave que sustenta la cifra en dólares. Si el costo real por fraude no detectado fuera la mitad (USD 20), el costo semanal de la semana del 16/11 bajaría a USD 1.259 frente a USD 507 de una semana normal (2,5 veces lo normal) y el impacto mensual adicional seguiría siendo USD 3.008: la recomendación de intervenir y reentrenar se mantiene, aunque el presupuesto máximo justificable para revisiones temporales se reduce a la mitad.

## Ejercicio 3: los resultados de tu proyecto, dos veces

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

### Entregable 1: `docs/resultados_tecnico.pdf`

Una diapositiva para otra persona del equipo de datos: el modelo y la línea base, la métrica de la Semana 11 con su esquema de validación, lo que mostró el monitoreo y las limitaciones, con los números.

### Entregable 2: `docs/resultados_ejecutivo.pdf`

La misma diapositiva para quien decide si se usa el modelo: un título que dice la conclusión, el resultado en la unidad de quien decide (dinero, tiempo, casos), qué recomiendan, qué necesitan y qué no hace el modelo. Sin el nombre del algoritmo ni de la métrica.

Puedes armar las dos diapositivas en lo que prefieras (Google Slides, PowerPoint, Markdown exportado) y guardarlas en PDF.

**¿Qué número de tu proyecto usaste en la versión ejecutiva que no aparece en la técnica? ¿De dónde salió?**

En [`docs/resultados_ejecutivo.pdf`](../proyecto_aplicado/docs/resultados_ejecutivo.pdf) se usó el **ahorro relativo de USD 290** frente a la alternativa sin ajuste en el piloto (diferencia entre USD 11.976 y USD 12.266 en `modelado/validacion_proyecto.csv`), la **mejora relativa de 28 % en aciertos del top-3** (`25,6 %` vs `20,0 %` sin priorización) y la **ventana de entrega de < 24 h** acordada en `docs/despliegue.md`, omitiendo el nombre del algoritmo y la Average Precision que sí figuran en [`docs/resultados_tecnico.pdf`](../proyecto_aplicado/docs/resultados_tecnico.pdf).

**¿Qué limitación dejaste en las dos versiones, y cómo la dijiste en cada una?**

La limitación central en ambas es que los números provienen de la muestra piloto reducida y que el año 2025 sigue reservado. En la versión técnica se formula como: *«muestra funcional de 7.700 pares / 400 publicaciones con 97,5 % de `afinidad_campo = desconocido`, sin texto libre y brecha entre modelos (0,0193) comparable a la desviación estándar (0,0179); requiere reentrenar en `pares_train.parquet` (2017–2024) y evaluar 2025»*. En la versión ejecutiva se traduce sin jerga como: *«los resultados provienen de un lote piloto reducido de 400 publicaciones con metadatos parcialmente incompletos; el año 2025 sigue reservado y la herramienta solo ordena candidatos para revisión humana, no aprueba vínculos automáticamente»*.

## Antes de la próxima sesión

**Lectura:** ["AI Model Lifecycle Management: From Development to Decommissioning"](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/), CognitiveView.

Hoy escribiste "qué no hace el modelo" en una diapositiva. Ahora imagina que sí lo hace mal: ¿bajo qué condición apagarías el modelo de tu proyecto, y quién tendría que enterarse?

Apagaría (retiraría o revertiría) el modelo de GrantMatch si durante al menos dos cortes semanales maduros consecutivos la Average Precision confirmada por curación cayera por debajo de la línea base (o >20 % bajo la referencia), si la degradación concentrara fallos en un grupo académico específico o si un cambio de esquema invalidara las entradas. Deben enterarse de inmediato el equipo de curación (usuarios del ranking), el responsable técnico del pipeline/MLOps y el líder del proyecto para activar el plan de contingencia (reversión a versión anterior o priorización por reglas simples).
