# 15.1 Ética operativa y criterios de retirada

> Objetivo: encontrar a quién daña un modelo que en promedio funciona, y escribir por adelantado cuándo se apaga, qué lo reemplaza y cuándo vuelve.

**Lectura previa:** ["Measuring Fairness"](https://pair.withgoogle.com/explorables/measuring-fairness/), Google PAIR. Mueve los controles y mira qué cambia en cada grupo.

**Referencias:**

- [Fair prediction with disparate impact (Chouldechova, 2017)](https://arxiv.org/abs/1610.07524)
- [Decommission: estándar técnico de IA del gobierno de Australia](https://www.digital.gov.au/policy/ai/AI-technical-standard/technical-standard-governments-use-artificial-intelligence-decommission)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 11: The Human Side of Machine Learning

## Contexto

### Error por grupo

Un promedio bueno puede esconder a un grupo que carga con casi todo el error. Por eso la métrica se separa por los grupos en que el error daña a alguien distinto: región, edad, tipo de cliente, tamaño de la compra.

Con un mínimo de casos. En un grupo de 8 personas, dos errores ya son 25%. Si no alcanza, se dice "sin evidencia" y se juntan más datos. No se dice "está bien".

### No se pueden igualar todos los errores

Chouldechova demostró en 2017 que un puntaje calibrado no puede tener a la vez las mismas falsas alarmas y los mismos casos perdidos en dos grupos con distinta proporción de positivos, salvo que acierte siempre. Hay que elegir qué error se iguala, y esa decisión se escribe con su razón.

Antes de elegir, revisa otra causa: que el modelo exagere el riesgo de un grupo. Eso es un error del modelo y se corrige.

### Quitar la columna no alcanza

Un modelo sin la columna `región` puede deducirla del código postal o de la distancia a la oficina. Se quita la columna para entrenar y se guarda para medir.

### Revisar, ajustar o retirar

| Decisión | Cuándo | Qué se hace |
|---|---|---|
| Revisar | Algo se ve raro y no hay evidencia de falla | Se investiga |
| Ajustar | Falla y se puede corregir | Se reentrena o cambia el umbral |
| Retirar | Hace más daño que no tenerlo | Se apaga y entra el respaldo |

### Criterio de retirada

1. **Condición:** una métrica que ya se mide y su límite.
2. **Persistencia:** cuántos periodos seguidos.
3. **Reemplazo:** qué responde cuando el modelo está apagado. Se prueba antes.
4. **Responsables:** quién decide y quién se entera.
5. **Regreso:** qué tiene que cumplir una versión nueva para volver.

Se escribe antes del problema, cuando nadie tiene un resultado que defender.

El interruptor permite apagar el modelo sin tocar el código, y deja escrito quién lo hizo y por qué.

### Privacidad

Quitar el nombre y la cédula no hace anónimos los datos. La fecha de nacimiento, el sexo y el barrio juntos pueden señalar a una sola persona. Guarda solo lo que el modelo usa y con menos detalle: rango de edad en lugar de fecha, ciudad en lugar de barrio.

## Ejercicio 1: retirada del modelo de tarifas

**Carpeta:** [`ejercicio1/`](./starter/ejercicio1/).

1. Mide el daño por tramo y por ruta, con un mínimo de 30 viajes (`TODO 1`).
2. Simula un puntaje calibrado en dos grupos y calcula sus dos errores (`TODO 2`).
3. Completa el criterio y aplícalo por semana (`TODO 3`).
4. En `interruptor.py`, responde con el respaldo cuando el modelo está apagado (`TODO 4`). Mide el respaldo antes de confiar en él.
5. Decide si la versión nueva puede volver (`TODO 5`).

## Ejercicio 2: error por subgrupo

**Notebook:** [`dano_por_grupo.ipynb`](./starter/ejercicio2/dano_por_grupo.ipynb), con solicitudes de crédito de cuatro regiones.

1. Calcula los dos errores por región.
2. Separa las regiones sin suficientes casos.
3. Encuentra la región afectada y su intervalo.
4. Compara el riesgo estimado con el real.
5. Corrige el riesgo de esa región y mide otra vez.

## Ejercicio 3: criterio de retirada

**Carpeta:** [`ejercicio3/`](./starter/ejercicio3/). Un modelo decide qué máquinas de una fábrica se revisan.

1. Completa las cinco partes en `criterio.json`.
2. Espera cuando la verdad no está completa.
3. Decide cada semana: mantener, revisar o retirar.
4. Responde con la regla anterior cuando el modelo está apagado.
5. Programa la condición de regreso.

```
python retirada.py
python comprobar.py
```

## Preguntas

**1.** Un modelo que preselecciona hojas de vida no usa el género. Aun así, con experiencia parecida, preselecciona al 40% de los hombres y al 20% de las mujeres. ¿Cuál es la explicación más probable y qué haces?

- A) Otras columnas lo reemplazan. Conservo el dato de género aparte, para medir la diferencia.
- B) El modelo aprendió con pocas mujeres. Copio sus hojas de vida hasta que sean la mitad.
- C) Otras columnas lo reemplazan. Borro el dato de género de todas las tablas, para que nadie lo use.
- D) El modelo no usa el género, así que la diferencia viene de las candidaturas. No cambio nada.

<details><summary>Respuesta</summary>

**A.** Quitar una columna no quita lo que otras dicen de ella. El modelo aprendió de decisiones pasadas. El género no entra al modelo, pero hay que conservarlo aparte: sin él no se puede medir si la diferencia sigue.

</details>

**2.** Un modelo se equivoca en el 4% de los casos. En la región Norte se equivoca en 2 de 6 casos, el 33%. Un compañero escribe en el informe: "El modelo discrimina a la región Norte". ¿Qué corriges?

- A) Que se quita al Norte del informe, porque un grupo de 6 casos no es representativo.
- B) Nada: 33% es ocho veces 4%, y una diferencia así no ocurre por azar.
- C) Que con 6 casos no se puede afirmar, y que faltan datos de esa región.
- D) Que el modelo funciona bien en todo el país, porque el error total es de 4%.

<details><summary>Respuesta</summary>

**C.** Con un caso menos, el error sería de 17%. Tampoco se puede afirmar que el modelo funcione bien ahí. Mientras se reúnen casos, una persona puede revisar las decisiones del Norte.

</details>

**3.** Un hospital publica datos para una investigación. Quita el nombre y la cédula, y deja la fecha de nacimiento, el barrio, el género y el diagnóstico. ¿Está protegida la identidad de los pacientes?

- A) Sí, si los investigadores firman que no van a buscar a los pacientes en otras fuentes.
- B) No: hay que quitar el diagnóstico, que es el dato más delicado de la tabla.
- C) Sí: sin el nombre ni la cédula, no queda ninguna columna que identifique a una persona.
- D) No: la fecha, el barrio y el género juntos pueden señalar a una sola persona.

<details><summary>Respuesta</summary>

**D.** Quien conozca a alguien del barrio y su cumpleaños puede encontrar su fila. Se reduce el detalle: año de nacimiento o rango de edad, y ciudad en lugar de barrio. Sin el diagnóstico, la investigación no tendría sentido.

</details>

**4.** El criterio para apagar un modelo dice: "Si cuesta más que la regla durante 3 semanas seguidas". Esta semana costó más, por un feriado. Las dos anteriores costó menos. Un gerente pide apagarlo hoy. ¿Qué haces?

- A) Cambio el criterio a una semana, para que la próxima vez se pueda apagar enseguida.
- B) Lo apago hoy, porque el modelo ya mostró que puede costar más que la regla.
- C) Sigo el criterio: investigo esta semana, informo al gerente y continúo midiendo.
- D) Lo reentreno con los datos del feriado, para que no vuelva a costar más.

<details><summary>Respuesta</summary>

**C.** Las tres semanas se escribieron para separar un problema de una semana rara. Cambiar el criterio después de ver un resultado le quita sentido. Si el modelo pudiera hacer un daño grave en un día, el criterio debía decirlo.

</details>

**5.** Dos barrios tienen distinta proporción de incidentes: 10% y 30%. Un puntaje bien calibrado da más falsas alarmas en el segundo. El municipio pide que los dos barrios tengan la misma proporción de falsas alarmas y de casos perdidos, sin perder la calibración. ¿Qué respondes?

- A) Que no se puede cumplir todo a la vez, y que hay que decidir qué error causa más daño y a quién.
- B) Que se logra usando el mismo umbral en los dos barrios, porque así la regla es igual para todos.
- C) Que se logra con un modelo más complejo, porque la diferencia se debe a que el actual se equivoca.
- D) Que se logra quitando el barrio, porque el puntaje ya no podría tratarlos de forma distinta.

<details><summary>Respuesta</summary>

**A.** Es un resultado matemático: si la proporción de casos es distinta, un puntaje calibrado no puede igualar los dos errores, salvo que sea perfecto. Ya se usa el mismo umbral y por eso aparece la diferencia. Es una decisión del municipio, no del modelo.

</details>

**6.** El modelo de precios falla y entra la regla de respaldo, escrita hace dos años. Los reclamos se duplican. En el plan, el equipo había anotado la condición, la persona responsable y el respaldo. ¿Qué faltó?

- A) Escribir una condición más estricta, para que el modelo no se apagara por una falla.
- B) Medir la regla cada cierto tiempo, para saber si todavía servía como respaldo.
- C) Esperar más antes de apagar el modelo, porque la regla necesitaba tiempo para funcionar.
- D) Avisar a los clientes del cambio, porque los reclamos se deben a que nadie les explicó.

<details><summary>Respuesta</summary>

**B.** Los precios de hace dos años ya no son los de hoy, y nadie revisaba la regla porque nunca se usaba. Un respaldo se mide con los mismos casos que el modelo. Si deja de servir, se actualiza antes de necesitarlo.

</details>

## Entrega

El notebook del ejercicio 2 con la salida guardada, `retirada.py` y `criterio.json`. Agrega dos líneas: qué región está afectada y qué le dirías a la cooperativa.
