# 02.2 Diseño de proyectos: viabilidad, riesgos y gestión de expectativas

> Objetivo: evaluar la viabilidad técnica y de negocio de un proyecto, comparar iniciativas por su valor esperado y escribir riesgos con supuestos que se puedan comprobar.

**Lectura previa:** ["Managing ML Projects: Feasibility"](https://developers.google.com/machine-learning/managing-ml-projects/feasibility), Google.

**Referencias:**

- [Premortems: Being smart at the start (McKinsey)](https://www.mckinsey.com/capabilities/strategy-and-corporate-finance/our-insights/bias-busters-premortems-being-smart-at-the-start)
- [Assessing the Feasibility of Research and Data Science Projects, de donde sale P(T) × P(C)](https://towardsdatascience.com/assessing-the-feasibility-of-research-and-data-science-projects-dcd8fe3215ae/)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 2: Introduction to Machine Learning Systems Design

## Contexto

La probabilidad de que un proyecto funcione combina dos preguntas:

```
P(S) = P(T) × P(C)
```

- **P(T), éxito técnico:** ¿se puede predecir con los datos que hay?
- **P(C), éxito de negocio:** si el modelo funciona, ¿alguien va a actuar con la predicción y eso cambia un resultado?

Las dos se multiplican. Si una es casi cero, la probabilidad de que el proyecto funcione también lo es.

Para comparar iniciativas, agrega cuánto vale cada una y cuánto cuesta:

```
valor esperado = P(T) × P(C) × valor − costo
```

La iniciativa con más probabilidad de éxito no siempre es la que más vale, y la de mayor valor no siempre cubre su costo.

### Riesgos

Un supuesto es algo que das por cierto para hacer el proyecto. Un riesgo es algo que puede pasar y que rompe ese supuesto. "Los datos pueden ser malos" no sirve, porque no dice qué hay que revisar. Cada riesgo tiene cuatro partes:

| Parte | Ejemplo |
|---|---|
| Supuesto | El 95% de los correos marcados como spam lo son |
| Cómo se verifica | Revisar a mano 200 correos marcados, esta semana |
| Severidad | Alta: el modelo aprendería de etiquetas equivocadas |
| Respuesta si ocurre | Usar solo correos marcados por dos personas |

En el **premortem** imaginas que el proyecto ya fracasó y cuentas qué pasó. Ayuda porque es más fácil explicar un fracaso que adivinar un riesgo.

## Ejercicio 1: dos iniciativas de un servicio de correo

Un servicio de correo evalúa dos proyectos para el próximo año:

| Iniciativa | P(T) | P(C) | Valor anual | Costo |
|---|---|---|---|---|
| Filtro de spam | 0.90 | 0.80 | 40 000 | 15 000 |
| Respuestas automáticas | 0.50 | 0.90 | 120 000 | 50 000 |

1. Define para el filtro de spam: predicción, datos, acción, quién decide y cómo se mide el resultado.
2. Calcula P(S) y el valor esperado de las dos iniciativas. Elige una.
3. Di qué tendría que pasar con P(T) de las respuestas automáticas para que cambie tu decisión.
4. Haz el premortem del filtro: pasó un año y nadie lo usa. Cuenta qué ocurrió.
5. Escribe dos riesgos técnicos y dos de negocio, con sus cuatro partes.

## Ejercicio 2: tres iniciativas de una cadena de clínicas dentales

La cadena tiene 14 sucursales. Cada una guarda los historiales en su propio sistema.

| Iniciativa | P(T) | P(C) | Valor anual | Costo |
|---|---|---|---|---|
| Recomendar el tratamiento de cada paciente | 0.35 | 0.40 | 300 000 | 90 000 |
| Predecir qué pacientes faltan a su cita | 0.80 | 0.75 | 80 000 | 20 000 |
| Detectar caries en radiografías | 0.60 | 0.50 | 200 000 | 45 000 |

1. Calcula P(S), el valor antes de costos y el valor esperado de cada una.
2. Ordénalas por P(S), por valor antes de costos y por valor esperado. Explica por qué cambia el orden.
3. Unificar los historiales de las 14 sucursales subiría P(T) de la primera a 0.70, por 25 000 dólares más. Di si conviene.
4. Elige una y escribe a la gerencia, en cuatro líneas, qué puede esperar y qué no.

## Ejercicio 3: premortem de las citas

La cadena eligió predecir quién va a faltar. Pasaron seis meses y el proyecto se canceló. Estas frases salieron en la reunión de cierre:

- "Una de cada cinco citas canceladas estaba registrada como si el paciente hubiera asistido."
- "El sistema marcaba a 60 pacientes al día y recepción solo alcanza a llamar a 15."
- "Lo probamos en la sucursal del centro. En las demás falla más."
- "Los recepcionistas siguieron llamando a los de siempre, porque nadie les explicó la lista."
- "Los pacientes nuevos no tienen historial y son los que más faltan."

1. Clasifica cada frase como riesgo técnico o riesgo de negocio.
2. Escribe el supuesto que se rompió en cada una.
3. Completa las otras tres partes: cómo se podía verificar antes de empezar, severidad y respuesta.
4. Elige el riesgo que habrías verificado primero y di por qué.

## Preguntas

**1.** Una empresa tiene dinero para un solo proyecto. El proyecto A tiene 90% de probabilidad de que se logre construir y 20% de que lo usen si funciona. Vale 500 000 dólares. El proyecto B tiene 60% de probabilidad de que se logre construir y 70% de que lo usen. Vale 250 000 dólares. Los dos cuestan lo mismo. ¿Cuál tiene mayor valor esperado?

- A) El B, porque sus probabilidades suman 130% y las del A suman 110%.
- B) El A, porque vale el doble y es más probable que se logre construir.
- C) El A, con 275 000 dólares, porque el promedio de sus probabilidades es 55%.
- D) El B, con 105 000 dólares. El A tiene 90 000.

<details><summary>Respuesta</summary>

**D.** El proyecto tiene que construirse y además usarse, así que las dos probabilidades se multiplican. A: 0.9 × 0.2 × 500 000 = 90 000. B: 0.6 × 0.7 × 250 000 = 105 000. El promedio y la suma esconden que el proyecto A casi nadie lo va a usar.

</details>

**2.** Una planta quiere predecir qué máquina va a fallar. Antes de empezar, el equipo encuentra cuatro problemas. ¿Cuál hace más difícil construir el modelo?

- A) La mitad de las fallas del historial no tiene la fecha en que ocurrió.
- B) El presupuesto para repuestos se aprueba en el segundo trimestre.
- C) El jefe de mantenimiento cambió y el nuevo no confirma si va a participar.
- D) Los técnicos prefieren planificar las visitas con su calendario de siempre.

<details><summary>Respuesta</summary>

**A.** Sin la fecha no se puede saber qué pasaba antes de cada falla, que es lo que el modelo tiene que aprender. Los otros tres problemas también son serios, pero tienen que ver con si alguien va a usar la predicción.

</details>

**3.** Un equipo va a construir un modelo que predice cuánto pan se vende cada día. Antes de empezar hace un premortem: imagina que el proyecto ya fracasó y cuenta qué pasó. ¿Cuál de estas frases sirve más?

- A) "Fracasó porque la inteligencia artificial es difícil y faltó tiempo".
- B) "Fracasó porque la predicción llegaba a las 8 y el pan se hornea a las 5".
- C) "El modelo se puede equivocar, así que vamos a probar varios algoritmos".
- D) "Vamos a revisar los riesgos cada semana con todas las áreas".

<details><summary>Respuesta</summary>

**B.** Dice qué pasó, cuándo y por qué, así que se puede comprobar hoy: basta con preguntar a qué hora se hornea y a qué hora están listos los datos. "Faltó tiempo" sirve para cualquier proyecto y no dice qué revisar. Las otras dos son planes, no una historia del fracaso.

</details>

**4.** Un modelo que detecta neumonía en radiografías se entrenó con pacientes de un solo hospital y ahí acierta el 93%. La empresa quiere venderlo a otros 20 hospitales. ¿Qué harías primero?

- A) Lo mido con radiografías de dos o tres de esos hospitales, porque sus pacientes y equipos pueden ser distintos.
- B) Lo vendo con una garantía de 93%, porque es un resultado medido con pacientes que el modelo no había visto.
- C) Pido a los médicos de los 20 hospitales que revisen el proyecto, porque sin su apoyo nadie lo va a usar.
- D) Aumento las radiografías del primer hospital, porque con más ejemplos el modelo va a servir en cualquier lugar.

<details><summary>Respuesta</summary>

**A.** La empresa está suponiendo que los otros hospitales se parecen al primero. Más datos del mismo lugar no lo comprueban. El apoyo de los médicos también importa, pero no dice si el modelo acierta con sus pacientes.

</details>

**5.** Un equipo hace un modelo que predice muy bien qué solicitudes de beca se van a aprobar. Pero la ley dice exactamente quién recibe la beca, y nadie puede cambiar esa decisión. ¿Qué probabilidad de éxito tiene el proyecto?

- A) Alta, porque lo más difícil era tener los datos y un modelo que acierte.
- B) Casi cero, porque la predicción no cambia ninguna decisión.
- C) Cerca de 50%, porque lo técnico está resuelto y lo de negocio no.
- D) No se sabe todavía, porque hay que esperar a que el modelo se use.

<details><summary>Respuesta</summary>

**B.** Un proyecto sirve si alguien hace algo distinto con la predicción. Aquí la decisión ya la tomó la ley. Como las dos probabilidades se multiplican, si una es casi cero, el resultado también.

</details>

**6.** La gerencia espera que un modelo "elimine el fraude". Hay unos 100 fraudes al mes. El equipo calcula que el modelo va a detectar 70, y que por cada fraude detectado va a haber 3 falsas alarmas. ¿Qué le dices a la gerencia antes de empezar?

- A) Que el modelo detecta el 70%, y que ese número va a subir cuando tenga más datos.
- B) Que cada mes van a pasar unos 30 fraudes. Las falsas alarmas son un tema interno del equipo.
- C) Que cada mes van a pasar unos 30 fraudes, y que alguien tendrá que revisar unos 280 casos.
- D) Que el modelo es muy preciso, y que las cifras se presentan cuando esté funcionando.

<details><summary>Respuesta</summary>

**C.** Son 70 fraudes más 210 falsas alarmas: 280 casos al mes. La gerencia tiene que saber si eso le sirve y si tiene gente para revisarlos. Si se entera después, un buen resultado le va a parecer malo.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. Hoy se asigna el [PSet 1](../../psets/pset-01/README.md), que vence en la 04.1.
