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

Las siete fases del curso se basan en dos metodologías conocidas:

| Metodología | Fases | Qué agrega |
|---|---|---|
| CRISP-DM (2000) | Negocio, datos, preparación, modelado, evaluación, despliegue | Un orden común para proyectos de datos |
| CRISP-ML(Q) (2021) | Las mismas, y monitoreo | Un control de calidad en cada fase y el modelo en producción |

### Volver a una fase

Un proyecto no recorre las fases una sola vez. Cuando algo falla, vuelves a la fase donde empezó el problema, que muchas veces no es la fase donde lo notaste.

| Qué observas | A dónde vuelves |
|---|---|
| Llegan valores que antes no existían o una columna cambió de unidad | Datos |
| Las entradas son las mismas, pero la misma entrada ahora termina en otro resultado | Modelo, con datos recientes |
| El modelo acierta y el negocio no mejora | Formular |
| El modelo acierta en el notebook y falla en el servicio | Features o despliegue |

### Evidencia

Para decir en qué fase empezó una falla necesitas un hecho del caso: una fecha, una cifra o una decisión que esté documentada. Si no lo tienes, es una hipótesis y se escribe así.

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

**1.** Un modelo estima cuánto va a comprar cada cliente. En marzo empezó a fallar. Llegan clientes con la misma edad, ciudad e historial de siempre, pero ahora compran la mitad que antes. El servicio funciona bien. ¿A qué fase del proyecto vuelves?

- A) A despliegue: el servicio debe estar entregando predicciones de antes de marzo.
- B) A formulación: el negocio tiene que aceptar que ahora se vende menos.
- C) A modelo: hay que entrenar otra vez, con datos posteriores a marzo.
- D) A datos: si los clientes son los mismos, seguro están llegando datos viejos.

<details><summary>Respuesta</summary>

**C.** Los clientes son los de siempre y compran distinto. El modelo aprendió cómo compraban antes, y eso ya no se cumple. En las otras tres fases no hay ningún hecho que indique un problema.

</details>

**2.** El equipo comercial dice que el modelo de recomendación "ya no acierta". No hay errores en el servicio y el tiempo de respuesta es normal. Todavía no tienes más información. ¿Qué haces primero?

- A) Vuelvo a la versión anterior, porque la queja dice que esta es peor.
- B) Entreno otra vez esta noche con todos los datos, porque un modelo nuevo acierta más.
- C) Muestro más recomendaciones, para compensar las que ya no aciertan.
- D) Mido el error semana por semana y veo desde cuándo cambió.

<details><summary>Respuesta</summary>

**D.** Una queja avisa que algo pasa y no dice qué. Reentrenar sin saber la causa puede enseñar datos dañados. Volver a la versión anterior solo ayuda si el problema empezó con el último cambio, y eso todavía no se sabe.

</details>

**3.** Alguien analiza el caso de Zillow y escribe: "La falla estuvo en los datos, porque seguramente estaban incompletos". ¿Qué le falta para que sea un argumento?

- A) Otra fase, porque una falla tan grande nunca empieza en un solo lugar.
- B) Un hecho del caso que lo demuestre, como una fecha o una cifra.
- C) El nombre del algoritmo, para saber qué datos necesitaba.
- D) La opinión de alguien de la empresa que confirme que faltaban datos.

<details><summary>Respuesta</summary>

**B.** "Seguramente" muestra que es una suposición. Puede ser cierta, pero el caso no lo dice. Un hecho sería cuántas casas compró Zillow en el trimestre o cuánto dinero perdió.

</details>

**4.** Un banco descubre, al monitorear su modelo de crédito, que rechaza más a las personas de Loja. Revisa el historial de entrenamiento y encuentra solo 40 clientes de esa ciudad entre 90 000. ¿En qué fase empezó el problema?

- A) En el despliegue, porque se usó en una ciudad nueva.
- B) En el monitoreo, porque nadie revisó antes por ciudad.
- C) En el modelo, porque aprendió a rechazar a esas personas.
- D) En los datos, porque casi no había clientes de Loja.

<details><summary>Respuesta</summary>

**D.** La causa es la muestra. El modelo rechaza porque casi no vio casos de esa ciudad, y el monitoreo es donde se notó. Agregar una alerta por ciudad ayuda a verlo antes, pero no corrige la causa.

</details>

**5.** En el notebook, un modelo tiene un AUC de 0.88. El AUC mide qué tan bien separa los casos: 1 es perfecto y 0.5 es adivinar. Desde el primer día en producción, su AUC es de 0.61, con clientes parecidos a los del entrenamiento. ¿Qué revisas primero?

- A) Si las columnas se calculan igual en el notebook y en producción.
- B) Si el umbral es el mismo, porque otro umbral cambia el AUC.
- C) Si el servicio es muy lento, porque eso baja la calidad de la predicción.
- D) Si los clientes cambiaron, porque un modelo se desgasta con los meses.

<details><summary>Respuesta</summary>

**A.** Un modelo que se desgasta empeora de a poco. Si falla desde el primer día, lo más probable es que reciba algo distinto a lo que recibió al entrenar. También puede pasar que el 0.88 fuera falso, porque una columna tenía la respuesta. El umbral no cambia el AUC.

</details>

**6.** Una universidad entrena un modelo que predice qué estudiantes van a abandonar la carrera. En el historial, "abandonó" es todo el que no se matriculó un semestre. La mitad de ellos estaba de intercambio y después volvió. Ahora el modelo marca sobre todo a estudiantes de idiomas. ¿Qué corriges primero?

- A) La definición de abandono, para no contar a quienes estaban de intercambio.
- B) Las columnas: quito la carrera, para que no marque a los estudiantes de idiomas.
- C) El modelo: uso uno más complejo, para que encuentre a los que sí abandonan.
- D) Los datos: agrego más años, para que haya más ejemplos de cada carrera.

<details><summary>Respuesta</summary>

**A.** El modelo aprendió bien lo que le enseñaste: a encontrar estudiantes que se van de intercambio. Si la respuesta está mal definida, otro modelo o más datos repiten el error. Por eso se vuelve a la fase de formular. Quitar la carrera esconde el síntoma, y los de intercambio siguen contando como abandono.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. El ejercicio 2 se hace en pareja y cada uno sube su archivo.
