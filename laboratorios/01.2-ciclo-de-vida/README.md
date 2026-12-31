# 01.2 Ciclo de vida de un proyecto de ciencia de datos

> Objetivo: describir las fases de un proyecto de ciencia de datos y ubicar, con hechos, en qué fase se originó una falla y a cuál hay que volver.

**Lectura previa:** ["Software Engineering for Machine Learning: A Case Study"](https://www.microsoft.com/en-us/research/wp-content/uploads/2019/03/amershi-icse-2019_Software_Engineering_for_Machine_Learning.pdf), Amershi y otros, Microsoft, 2019. Lee las secciones I, II y VII.

**Referencias:**

- [CRISP-ML(Q), las fases de un proyecto de machine learning](https://ml-ops.org/content/crisp-ml)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 1: Overview of Machine Learning Systems

## Contexto

| Fase | Qué se hace | Qué deja |
|---|---|---|
| 1. Formular | Convertir el objetivo de negocio en una predicción y una métrica | Problema definido y criterio de éxito |
| 2. Datos | Conseguir, limpiar y etiquetar | Dataset con su diagnóstico de calidad |
| 3. Features | Construir las variables que el modelo va a recibir | Transformaciones que se pueden repetir |
| 4. Modelo | Comparar opciones y evaluarlas | Modelo elegido y la evidencia |
| 5. Desplegar | Poner la predicción donde alguien la usa | Servicio o proceso por lotes |
| 6. Monitorear | Comparar lo que predice con lo que pasa | Métricas y alertas |
| 7. Comunicar | Reportar resultados y límites, durante todo el proyecto | Decisiones de negocio |

### Metodologías

Las siete fases salen de dos metodologías conocidas:

| Metodología | Fases | Qué agrega |
|---|---|---|
| CRISP-DM (2000) | Negocio, datos, preparación, modelado, evaluación, despliegue | Un orden común para proyectos de datos |
| CRISP-ML(Q) (2021) | Las mismas, y monitoreo | Un control de calidad en cada fase y el modelo en producción |

### Volver a una fase

El ciclo es iterativo. Cuando algo falla, vuelves a la fase que indica la evidencia, que muchas veces no es la fase donde lo notaste.

| Qué observas | A dónde vuelves |
|---|---|
| Llegan valores que antes no existían o una columna cambió de unidad | Datos |
| Las entradas son las mismas, pero la misma entrada ahora termina en otro resultado | Modelo, con datos recientes |
| El modelo acierta y el negocio no mejora | Formular |
| El modelo acierta en el notebook y falla en el servicio | Features o despliegue |

### Evidencia

Ubicar una falla en una fase exige un hecho del caso: una fecha, una cifra, una decisión documentada. Sin ese hecho es una hipótesis, y se escribe como hipótesis.

## Ejercicio 1: Zillow Offers

Zillow, la plataforma inmobiliaria más grande de Estados Unidos, usó un algoritmo para comprar casas directamente a sus dueños y revenderlas con margen. El 2 de noviembre de 2021 anunció el cierre del negocio: en el tercer trimestre había comprado 9680 casas, muchas por más de lo que ya esperaba recibir al venderlas, registró una pérdida de 304 millones de dólares y despidió a cerca de 2000 personas.

1. Escribe qué implicó cada una de las siete fases para Zillow.
2. Marca con un hecho del caso la fase donde se originó la falla. Si no hay un hecho, márcalo como hipótesis.
3. Separa la fase donde se originó de la fase donde se detectó.
4. Lee estas mediciones, inventadas para el ejercicio, y decide a qué fase volver:

| Mes | Error del modelo | Casas compradas | Precio promedio de la zona |
|---|---|---|---|
| Junio | 3% | 1800 | 310 000 |
| Julio | 4% | 2900 | 318 000 |
| Agosto | 7% | 3600 | 309 000 |
| Septiembre | 11% | 3180 | 296 000 |

5. Di qué dato mirarías para confirmar esa decisión antes de reentrenar.

## Ejercicio 2: un caso en siete fases

En pareja. Elige uno de los tres casos:

- [Caso A: la herramienta de reclutamiento de Amazon](./casos/caso-a-amazon-reclutamiento.md)
- [Caso B: Google Flu Trends](./casos/caso-b-google-flu-trends.md)
- [Caso C: el modelo de sepsis de Epic](./casos/caso-c-epic-sepsis.md)

1. Haz una tabla con las siete fases y qué hizo el equipo en cada una.
2. Agrega a cada fila el hecho del caso que la sostiene. Si el caso no lo dice, escribe "no está documentado".
3. Nombra la fase donde se originó la falla y la fase donde se detectó.
4. Di a qué fase tendría que haber vuelto el equipo y qué habría cambiado ahí.

## Ejercicio 3: diagnóstico de una caída

Un modelo predice qué pacientes van a faltar a su cita. Hace cuatro meses que está en uso y su recall bajó de 0.74 a 0.55. El código no cambió. Tienes tres registros:

| Mes | Recall | Citas | Edad promedio | Distancia promedio | Citas sin teléfono |
|---|---|---|---|---|---|
| 1 | 0.74 | 4100 | 41 | 6.2 | 3% |
| 2 | 0.73 | 4250 | 41 | 6.1 | 3% |
| 3 | 0.58 | 4180 | 42 | 3.8 | 3% |
| 4 | 0.55 | 4300 | 41 | 3.8 | 4% |

- El 2 del mes 3, el proveedor de mapas actualizó su API.
- Una distancia de 6.2 kilómetros equivale a 3.85 millas.

1. Di qué columna cambió y cuándo.
2. Escribe la causa más probable y el hecho que la sostiene.
3. Decide a qué fase vuelves y por qué reentrenar con los últimos dos meses no arregla el origen.
4. Propón una comprobación automática que habría avisado el día 2.

## Preguntas

**1.** Un modelo que estima cuánto compra cada cliente empezó a fallar en marzo. Los clientes que llegan tienen la misma edad, ciudad e historial de siempre, pero ahora los que tienen un mismo perfil compran la mitad. El servicio responde bien. ¿A qué fase del proyecto conviene volver?

- A) A la de modelo, para entrenar con datos posteriores a marzo: el mismo tipo de cliente ahora da otro resultado.
- B) A la de datos, para revisar la ingesta: si las entradas no cambiaron, es probable que estén llegando datos viejos.
- C) A la de despliegue, para revisar el servicio: puede estar entregando predicciones calculadas antes de marzo.
- D) A la de formulación, para cambiar la métrica de éxito: el negocio ya no puede esperar las ventas de antes.

<details><summary>Respuesta</summary>

**A.** Las entradas son las de siempre y el resultado cambió, así que el modelo aprendió una relación que ya no existe. Las otras fases son posibles en otro caso, pero aquí no hay ningún hecho que las señale.

</details>

**2.** El equipo comercial dice que el modelo de recomendación "ya no acierta". No hay errores en el servicio y el tiempo de respuesta es normal. Todavía no tienes más información. ¿Cuál es el primer paso?

- A) Bajar el umbral para mostrar más recomendaciones, y así compensar las que ya no aciertan.
- B) Medir el error semana por semana y revisar si cambiaron las entradas, el resultado o algo del proceso.
- C) Volver a la versión anterior del modelo, porque la queja indica que la última versión es peor.
- D) Reentrenar esta noche con todos los datos disponibles, porque un modelo reciente siempre acierta más.

<details><summary>Respuesta</summary>

**B.** Una queja avisa que algo pasa y no dice qué. Reentrenar sin saber la causa puede enseñar datos dañados. Volver a la versión anterior solo ayuda si el problema empezó con el último cambio, y eso todavía no se sabe.

</details>

**3.** Alguien analiza el caso de Zillow y escribe: "La falla estuvo en los datos, porque seguramente estaban incompletos". ¿Qué le falta a esa afirmación?

- A) El nombre del algoritmo, porque sin él no se puede saber qué datos necesitaba.
- B) Una segunda fase, porque una falla de ese tamaño nunca empieza en un solo lugar.
- C) La opinión de alguien de la empresa que confirme que los datos tenían problemas.
- D) Un hecho del caso que la respalde, como una fecha o una cifra.

<details><summary>Respuesta</summary>

**D.** "Seguramente" muestra que es una suposición. Puede ser cierta, pero el caso no la documenta. Un hecho sería la cantidad de casas compradas en el trimestre o la pérdida que se registró.

</details>

**4.** Un banco descubre, al monitorear su modelo de crédito, que rechaza más a las personas de Loja. Revisa el historial de entrenamiento y encuentra solo 40 clientes de esa ciudad entre 90 000. ¿Dónde se originó el problema y dónde se detectó?

- A) Se originó en los datos, por la muestra tan pequeña de Loja, y se detectó en el monitoreo.
- B) Se originó en el despliegue, porque se usó en una ciudad nueva, y se detectó en el modelo.
- C) Se originó en el modelo, porque aprendió a rechazar a esas personas, y se detectó en los datos.
- D) Se originó en el monitoreo, porque nadie revisó por ciudad antes, y se detectó en los datos.

<details><summary>Respuesta</summary>

**A.** La causa es la muestra. El modelo rechaza porque casi no vio casos de esa ciudad, y el monitoreo es donde se notó. Agregar una alerta por ciudad ayuda a verlo antes, pero no corrige la causa.

</details>

**5.** Un modelo tiene un AUC de 0.88 en el notebook. Desde el primer día en producción, su AUC es de 0.61. Los clientes son del mismo tipo que en el entrenamiento. ¿Qué revisas primero?

- A) Que el servicio tenga suficientes réplicas, porque una respuesta lenta baja la calidad de la predicción.
- B) Que los hábitos de los clientes hayan cambiado, porque un modelo pierde precisión con el paso de los meses.
- C) Que las columnas se calculen igual en el notebook y en el servicio, y que ninguna contenga la respuesta.
- D) Que el umbral sea el mismo en los dos lados, porque un umbral distinto cambia el AUC.

<details><summary>Respuesta</summary>

**C.** Un modelo que se desgasta empeora con el tiempo. Una caída desde el primer día señala que el servicio calcula algo distinto, o que el 0.88 estaba inflado por una fuga de información. El umbral no cambia el AUC, porque el AUC recorre todos los umbrales.

</details>

**6.** En la fase de datos, un equipo descubre que el 70% de los registros no tiene la fecha en que falló cada máquina. Esa fecha es lo que el modelo tiene que predecir. El informe final está previsto para dentro de cuatro meses. ¿Qué conviene hacer con el hallazgo?

- A) Seguir con el 30% que tiene fecha, porque los detalles técnicos no le sirven a quien financia el proyecto.
- B) Anotarlo como una limitación y presentarlo en el informe final, junto con el resultado del modelo.
- C) Completar las fechas que faltan con la mediana, y comunicarlo solo si el modelo no alcanza la meta.
- D) Comunicarlo ahora a quien financia el proyecto, con lo que implica y las opciones, para decidir si se sigue.

<details><summary>Respuesta</summary>

**D.** Comunicar es parte de todas las fases. Hoy se puede decidir si se reduce el alcance, se recuperan las fechas o se detiene el proyecto. En cuatro meses ya se gastó el dinero. Inventar las fechas sería peor: el modelo aprendería fallas que no ocurrieron.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. El ejercicio 2 se hace en pareja y cada uno sube su archivo.
