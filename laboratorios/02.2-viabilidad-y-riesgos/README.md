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

**1.** Una empresa puede financiar un solo proyecto. El proyecto A tiene 90% de probabilidad de éxito técnico, 20% de que el negocio lo use si funciona y un valor de 500 000 dólares. El proyecto B tiene 60%, 70% y 250 000 dólares. Los dos cuestan lo mismo. ¿Cuál conviene, si se decide por el valor esperado?

- A) El B: la suma de sus probabilidades es 1.3 y la de A es 1.1.
- B) El B: su valor esperado es de 105 000 dólares y el de A es de 90 000.
- C) El A: vale el doble que B y es mucho más probable que se logre construir.
- D) El A: el promedio de sus probabilidades es 55% y su valor esperado, 275 000 dólares.

<details><summary>Respuesta</summary>

**B.** El proyecto tiene que funcionar y además usarse, así que las probabilidades se multiplican. A: 0.9 × 0.2 × 500 000 = 90 000. B: 0.6 × 0.7 × 250 000 = 105 000. Promediarlas o sumarlas esconde que a A casi nadie lo usaría.

</details>

**2.** Una planta quiere predecir qué máquina va a fallar. Antes de empezar, el equipo encuentra cuatro problemas. ¿Cuál reduce de forma más directa la probabilidad de éxito técnico?

- A) El jefe de mantenimiento cambió y el nuevo no confirma si va a participar.
- B) El presupuesto para repuestos se aprueba recién en el segundo trimestre.
- C) Los técnicos prefieren planificar las visitas con su calendario de siempre.
- D) La mitad de las fallas del historial no tiene la fecha en que ocurrió.

<details><summary>Respuesta</summary>

**D.** Sin la fecha no se puede construir lo que el modelo tiene que predecir. Los otros tres problemas son serios, pero afectan la probabilidad de negocio: si alguien va a actuar cuando el modelo avise.

</details>

**3.** Un equipo escribe los riesgos de su proyecto de ventas. ¿Cuál está escrito de forma que se pueda comprobar antes de construir el modelo?

- A) El modelo podría no alcanzar la precisión que espera la gerencia. Lo sabremos cuando termine la fase de modelado.
- B) Suponemos que el 90% de las ventas tiene código de cliente. Lo comprobamos esta semana con una consulta.
- C) Los vendedores podrían no usar la herramienta. Hacemos una capacitación después del lanzamiento para evitarlo.
- D) Los datos podrían tener problemas de calidad. Lo resolvemos con una limpieza completa antes de entrenar el modelo.

<details><summary>Respuesta</summary>

**B.** Nombra un supuesto con una cifra, dice cómo se comprueba y qué se hará si no se cumple. Los demás sirven para cualquier proyecto y se descubren tarde, cuando el dinero ya se gastó.

</details>

**4.** Un modelo que detecta neumonía en radiografías se entrenó con pacientes de un solo hospital y ahí acierta el 93%. La empresa quiere venderlo a otros 20 hospitales. ¿Qué conviene hacer primero?

- A) Medirlo con radiografías de dos o tres de esos hospitales, porque sus pacientes y equipos pueden ser distintos.
- B) Pedir a los médicos de los 20 hospitales que revisen el proyecto, porque sin su apoyo nadie lo va a usar.
- C) Aumentar las radiografías del primer hospital, porque con más ejemplos el modelo va a servir en cualquier lugar.
- D) Venderlo con una garantía de 93%, porque es un resultado medido con pacientes que el modelo no había visto.

<details><summary>Respuesta</summary>

**A.** El supuesto en riesgo es que los otros hospitales se parecen al primero. Más datos del mismo lugar no lo comprueban. El apoyo de los médicos también importa, pero no dice si el modelo acierta con sus pacientes.

</details>

**5.** Un equipo tiene datos completos y un modelo que predice muy bien qué solicitudes de una beca se van a aprobar. La ley fija los requisitos de la beca y nadie puede cambiar la decisión. ¿Qué dices sobre la probabilidad de éxito del proyecto?

- A) No se puede estimar todavía, porque la adopción solo se conoce cuando el modelo está en uso.
- B) Es alta, porque lo más difícil era conseguir los datos y construir un modelo que acierte.
- C) Es cercana a 50%, porque el éxito técnico es casi seguro y el de negocio es casi nulo.
- D) Es casi cero, porque la predicción no va a cambiar ninguna decisión.

<details><summary>Respuesta</summary>

**D.** Para que el proyecto sirva, alguien tiene que hacer algo distinto con la predicción. Aquí la ley ya decidió. Con una probabilidad de negocio cercana a cero, el producto también lo es, por muy bueno que sea el modelo.

</details>

**6.** La gerencia espera que un modelo "elimine el fraude". El equipo calcula que va a detectar 70 de cada 100 fraudes, con 3 falsas alarmas por cada fraude detectado. Hay unos 100 fraudes al mes. ¿Qué conviene decir antes de empezar?

- A) Que el modelo detecta el 70% y que ese porcentaje va a subir cuando tenga más datos de entrenamiento.
- B) Que el modelo es muy preciso, y que las cifras se presentan cuando haya resultados reales en producción.
- C) Que van a pasar unos 30 fraudes al mes, y que alguien tendrá que revisar unos 280 casos.
- D) Que van a pasar unos 30 fraudes al mes, y que las falsas alarmas son un detalle interno del equipo.

<details><summary>Respuesta</summary>

**C.** Son 70 fraudes detectados y 210 falsas alarmas: 280 revisiones al mes. La gerencia tiene que decidir si le sirve y si tiene quién las haga. Prometer que va a mejorar o callar las revisiones convierte un buen resultado en una decepción.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. Hoy se asigna el [PSet 1](../../psets/pset-01/README.md), que vence en la 04.1.
