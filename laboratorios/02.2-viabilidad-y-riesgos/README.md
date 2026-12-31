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

Se multiplican. Si una de las dos es casi cero, el proyecto también.

Para comparar iniciativas, agrega cuánto vale cada una y cuánto cuesta:

```
valor esperado = P(T) × P(C) × valor − costo
```

La iniciativa con más probabilidad de éxito no siempre es la que más vale, y la de mayor valor no siempre cubre su costo.

### Riesgos

Un riesgo es un evento que rompe un supuesto del proyecto. "Los datos pueden ser malos" no sirve, porque no dice qué revisar. Cada riesgo lleva cuatro partes:

| Parte | Ejemplo |
|---|---|
| Supuesto | El 95% de los correos marcados como spam lo son |
| Cómo se verifica | Revisar a mano 200 correos marcados, esta semana |
| Severidad | Alta: el modelo aprendería de etiquetas equivocadas |
| Respuesta si ocurre | Usar solo correos marcados por dos personas |

En el **premortem** asumes que el proyecto ya fracasó y cuentas qué pasó. Es más fácil explicar un fracaso que imaginar un riesgo.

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

**1.** Dos proyectos: el primero con P(T) = 0.9, P(C) = 0.2 y valor de 500 000. El segundo con P(T) = 0.6, P(C) = 0.7 y valor de 250 000. Cuestan lo mismo. ¿Cuál conviene?

- A) El segundo, porque su valor esperado es 105 000 contra 90 000 del primero.
- B) El primero, porque su valor es el doble y eso compensa cualquier probabilidad.
- C) El primero, porque su éxito técnico es de 0.9 y es lo que decide si se construye.
- D) El segundo, porque la suma de sus dos probabilidades es mayor que la del primero.

<details><summary>Respuesta</summary>

**A.** 0.9 × 0.2 × 500 000 = 90 000. 0.6 × 0.7 × 250 000 = 105 000. Las probabilidades se multiplican, no se suman.

</details>

**2.** ¿Qué hallazgo afecta de forma más directa a P(T)?

- A) El área que usaría la predicción cambió de gerente y no confirma si va a participar.
- B) La mitad de los registros no tiene la fecha en que ocurrió la falla que se quiere predecir.
- C) El presupuesto de mantenimiento se decide recién en el segundo trimestre.
- D) Los técnicos prefieren planificar sus visitas con el calendario de siempre.

<details><summary>Respuesta</summary>

**B.** Sin la fecha no se puede construir el target. Los otros tres hallazgos afectan a P(C): si alguien va a actuar con la predicción.

</details>

**3.** ¿Cuál es un riesgo bien escrito?

- A) Los datos podrían tener problemas de calidad que afecten los resultados del modelo.
- B) El modelo podría no alcanzar la precisión que espera la gerencia del proyecto.
- C) Existe la posibilidad de que los usuarios no adopten la herramienta después del lanzamiento.
- D) Suponemos que el 90% de las ventas tiene código de cliente. Se verifica con una consulta esta semana.

<details><summary>Respuesta</summary>

**D.** Nombra un supuesto con una cifra y dice cómo comprobarlo. Los demás son ciertos para cualquier proyecto y no indican qué revisar.

</details>

**4.** Un modelo de diagnóstico se entrenó con pacientes de un solo hospital. El equipo quiere venderlo a otros 20. ¿Qué supuesto está en riesgo?

- A) Que los pacientes y equipos de los otros hospitales se parezcan a los del primero.
- B) Que el modelo responda en menos de un segundo en todos los hospitales.
- C) Que los médicos del primer hospital hayan aprobado el proyecto original.
- D) Que los 20 hospitales paguen el mismo precio por cada diagnóstico.

<details><summary>Respuesta</summary>

**A.** Se comprueba evaluando el modelo con datos de dos o tres hospitales nuevos antes de vender.

</details>

**5.** Un proyecto tiene datos completos y un modelo excelente. La decisión que apoya la toma una ley y no se puede cambiar. ¿Cuánto vale P(S)?

- A) Es alta, porque el éxito técnico está casi asegurado.
- B) Es media, porque promedia una probabilidad alta con una baja.
- C) Es casi cero, porque la predicción no cambia ninguna acción.
- D) No se puede calcular hasta que el modelo esté en producción.

<details><summary>Respuesta</summary>

**C.** P(C) es casi cero. Al multiplicar, P(S) también, sin importar qué tan bueno sea el modelo.

</details>

**6.** La gerencia espera que el modelo "elimine el fraude". El equipo estima que detectará el 70%, con 3 falsas alarmas por cada fraude. ¿Qué conviene comunicar antes de empezar?

- A) Que el objetivo se va a cumplir cuando el modelo tenga más datos.
- B) Que el modelo es muy preciso, sin entrar en detalles técnicos.
- C) Que conviene esperar a tener resultados antes de hablar de cifras.
- D) Que quedará un 30% sin detectar y cuántas revisiones hará el equipo por día.

<details><summary>Respuesta</summary>

**D.** La gerencia tiene que decidir si eso le sirve y si tiene gente para las revisiones. Decirlo después del lanzamiento convierte un buen resultado en una decepción.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. Hoy se asigna el [PSet 1](../../psets/pset-01/README.md), que vence en la 04.1.
