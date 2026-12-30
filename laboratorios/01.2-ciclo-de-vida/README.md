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

**1.** Un modelo de demanda empezó a fallar en marzo. Las entradas tienen la misma distribución de siempre. Los clientes con el mismo perfil ahora compran la mitad. ¿A qué fase conviene volver?

- A) A modelar con datos recientes, porque cambió la relación entre entradas y resultado.
- B) A desplegar, porque el servicio está entregando predicciones atrasadas.
- C) A datos, porque una distribución estable indica que la ingesta está fallando.
- D) A comunicar, porque el negocio debe ajustar sus expectativas de venta.

<details><summary>Respuesta</summary>

**A.** Las entradas no cambiaron, así que la ingesta no es la sospechosa. Lo que cambió es qué resultado produce la misma entrada, y eso se aprende de nuevo con datos posteriores al cambio.

</details>

**2.** El tiempo de respuesta de una API es normal y no hay errores. El equipo comercial dice que el modelo "ya no acierta". ¿Qué haces primero?

- A) Reentrenar esta misma noche con todos los datos disponibles hasta hoy.
- B) Medir el error por semana y revisar si cambiaron las entradas o las etiquetas.
- C) Bajar el umbral de decisión para que el modelo marque más casos.
- D) Volver a la fase de formulación y cambiar la métrica de éxito.

<details><summary>Respuesta</summary>

**B.** Una queja no dice qué cambió. Reentrenar sin diagnosticar puede aprender de datos dañados, y mover el umbral no recupera un modelo que ordena mal los casos.

</details>

**3.** En el caso Zillow, alguien escribe: "La falla estuvo en los datos, porque seguramente eran incompletos". ¿Qué le falta?

- A) Una segunda fase, porque ninguna falla se origina en una sola.
- B) El nombre del algoritmo que usó la empresa para calcular precios.
- C) La fecha en que la empresa decidió empezar a comprar casas.
- D) Un hecho del caso que lo muestre. Así como está es una hipótesis.

<details><summary>Respuesta</summary>

**D.** "Seguramente" es la señal. La frase puede ser cierta, pero el caso que tienes no lo documenta.

</details>

**4.** Un banco detecta en monitoreo que su modelo rechaza más a personas de una ciudad. Al revisar, encuentra que el historial de entrenamiento casi no tenía clientes de ahí. ¿Dónde se originó y dónde se detectó?

- A) Se originó en los datos y se detectó en el monitoreo.
- B) Se originó en el modelo y se detectó en los datos.
- C) Se originó en el monitoreo y se detectó en el despliegue.
- D) Se originó en la formulación y se detectó en el modelo.

<details><summary>Respuesta</summary>

**A.** La causa es la muestra de entrenamiento, que pertenece a la fase de datos. El monitoreo es donde se vio. Arreglar solo el monitoreo deja la causa igual.

</details>

**5.** Un modelo tiene 0.88 de AUC en el notebook y 0.61 en producción desde el primer día. ¿Qué revisas primero?

- A) Que hayan pasado suficientes meses para que el modelo se degrade.
- B) Que la métrica de negocio esté escrita en el documento de propuesta.
- C) Que las features se calculen igual en el notebook y en el servicio.
- D) Que el informe técnico explique las limitaciones del modelo.

<details><summary>Respuesta</summary>

**C.** La degradación toma tiempo. Una caída desde el primer día apunta a una diferencia entre entrenar y servir, o a una fuga de información que infló el 0.88.

</details>

**6.** ¿Qué describe mejor la fase de comunicar?

- A) Presentar el resultado final cuando el modelo ya está en producción.
- B) Escribir la documentación del código para el equipo de ingeniería.
- C) Pedir aprobación del presupuesto antes de empezar el proyecto.
- D) Reportar resultados y límites en cada fase, para decidir si se sigue.

<details><summary>Respuesta</summary>

**D.** Si el diagnóstico de datos muestra que no hay etiquetas, eso se comunica en la fase 2. Esperar al final cuesta los meses que siguieron.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. El ejercicio 2 se hace en pareja y cada uno sube su archivo.
