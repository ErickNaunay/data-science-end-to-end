# 15.1 Ética operativa y criterios de retirada

> Objetivo: encontrar a quién daña un modelo que en promedio funciona, y escribir por adelantado cuándo se apaga, qué lo reemplaza y cuándo vuelve.

**Lectura previa:** ["Measuring Fairness"](https://pair.withgoogle.com/explorables/measuring-fairness/), Google PAIR. Mueve los controles y mira qué cambia en cada grupo.

**Referencias:**

- [Fair prediction with disparate impact (Chouldechova, 2017)](https://arxiv.org/abs/1610.07524)
- [Decommission: estándar técnico de IA del gobierno de Australia](https://www.digital.gov.au/policy/ai/AI-technical-standard/technical-standard-governments-use-artificial-intelligence-decommission)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 11: The Human Side of Machine Learning

## Contexto

### Error por grupo

Un modelo puede tener un buen promedio y equivocarse casi siempre con el mismo grupo de personas. Por eso conviene medir el error por separado en cada región, edad o tipo de cliente.

Hacen falta suficientes casos en cada grupo. Si un grupo tiene 8 personas, dos errores ya son 25%. Cuando hay muy pocos, escribe que no tienes evidencia y reúne más datos. No escribas que el modelo está bien.

### No se pueden igualar todos los errores

Un modelo puede equivocarse de dos formas: avisar cuando no pasa nada (falsa alarma) o no avisar cuando sí pasa (caso perdido). Chouldechova demostró en 2017 que, si en un grupo hay más casos que en el otro, un modelo con probabilidades correctas no puede tener los mismos dos errores en ambos grupos, salvo que acierte siempre. Hay que escoger cuál de los dos se iguala, y escribir por qué.

Antes de escoger, revisa si el modelo le pone a un grupo un riesgo mayor que el real. Eso es un error del modelo y sí se puede corregir.

### Quitar la columna no alcanza

Si le quitas al modelo la columna `región`, puede deducirla del código postal o de la distancia a la oficina. Quítala para entrenar, pero guárdala aparte: la necesitas para medir el error de cada región.

### Revisar, ajustar o retirar

| Decisión | Cuándo | Qué se hace |
|---|---|---|
| Revisar | Algo se ve raro y no hay evidencia de falla | Se investiga |
| Ajustar | Falla y se puede corregir | Se reentrena o cambia el umbral |
| Retirar | Hace más daño que no tenerlo | Se apaga y entra el respaldo |

### Criterio de retirada

1. **Condición:** qué métrica se mira y desde qué valor se apaga el modelo.
2. **Persistencia:** cuántas semanas seguidas tiene que pasar.
3. **Reemplazo:** qué responde cuando el modelo está apagado. Hay que probarlo antes.
4. **Responsables:** quién decide y quién se entera.
5. **Regreso:** qué tiene que cumplir una versión nueva para volver.

Se escribe antes de que haya un problema, porque después cada persona defiende su resultado.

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

**1.** Un modelo elige qué hojas de vida pasan a entrevista. No recibe el género. Aun así, entre personas con experiencia parecida, elige al 40% de los hombres y al 20% de las mujeres. ¿Qué es lo más probable?

- A) Que es casualidad, porque el modelo trata a todos con la misma regla.
- B) Que otras columnas, como los años sin trabajar, reemplazan al género.
- C) Que la diferencia no viene del modelo, porque nunca vio el género.
- D) Que el género está escondido en los datos con otro nombre de columna.

<details><summary>Respuesta</summary>

**B.** El modelo aprendió de decisiones pasadas y encuentra otras columnas que se parecen al género. No alcanza con quitar la columna. Conviene guardarla aparte, porque sin ella no puedes medir si la diferencia sigue.

</details>

**2.** Un modelo se equivoca en el 4% de los casos. En la región Norte se equivoca en 2 de 6 casos, el 33%. Un compañero escribe en el informe: "El modelo discrimina a la región Norte". ¿Está bien escrito?

- A) No, porque con 6 casos no se puede afirmar. Faltan datos de esa región.
- B) Sí, porque 33% es ocho veces más que 4%, y eso no pasa por casualidad.
- C) No. Hay que quitar al Norte del informe, porque son muy pocos casos.
- D) No, porque el error total es de 4% y el modelo funciona bien en todo el país.

<details><summary>Respuesta</summary>

**A.** Con un caso menos, el error sería de 17%. Tampoco se puede afirmar que el modelo funcione bien ahí. Mientras se reúnen casos, una persona puede revisar las decisiones del Norte.

</details>

**3.** Un hospital publica datos para una investigación. Quita el nombre y la cédula, y deja la fecha de nacimiento, el barrio, el género y el diagnóstico. ¿Está protegida la identidad de los pacientes?

- A) Sí: sin el nombre ni la cédula, no queda ninguna columna que identifique a una persona.
- B) Sí, si los investigadores firman que no van a buscar a los pacientes en otras fuentes.
- C) No: hay que quitar el diagnóstico, que es el dato más delicado de la tabla.
- D) No: la fecha, el barrio y el género juntos pueden señalar a una sola persona.

<details><summary>Respuesta</summary>

**D.** Quien conozca a alguien del barrio y su cumpleaños puede encontrar su fila. Se reduce el detalle: año de nacimiento o rango de edad, y ciudad en lugar de barrio. Sin el diagnóstico, la investigación no tendría sentido.

</details>

**4.** El criterio para apagar un modelo dice: "Si cuesta más que la regla durante 3 semanas seguidas". Esta semana costó más, por un feriado. Las dos anteriores costó menos. Un gerente pide apagarlo hoy. ¿Qué haces?

- A) Lo reentreno con los datos del feriado, para que no vuelva a costar más.
- B) Lo apago hoy, porque el modelo ya mostró que puede costar más que la regla.
- C) Sigo el criterio: investigo esta semana, informo al gerente y continúo midiendo.
- D) Cambio el criterio a una semana, para que la próxima vez se pueda apagar enseguida.

<details><summary>Respuesta</summary>

**C.** Las tres semanas se escribieron para separar un problema de una semana rara. Cambiar el criterio después de ver un resultado le quita sentido. Si el modelo pudiera hacer un daño grave en un día, el criterio debía decirlo.

</details>

**5.** Un modelo estima el riesgo de incidentes en dos barrios. En el primero ocurren en 10 de cada 100 casos y en el segundo, en 30. Sus probabilidades son correctas en los dos, pero en el segundo hay más falsas alarmas. El municipio pide que los dos barrios tengan los mismos errores, sin que las probabilidades dejen de ser correctas. ¿Se puede?

- A) Sí, si se usa el mismo umbral en los dos barrios.
- B) No. Hay que escoger cuál de los errores se iguala.
- C) Sí, con un modelo más complejo que se equivoque menos.
- D) Sí, si el modelo deja de recibir el barrio.

<details><summary>Respuesta</summary>

**B.** Está demostrado con matemáticas: si en un grupo hay más incidentes que en el otro, un modelo con probabilidades correctas no puede tener los mismos errores en los dos, salvo que nunca se equivoque. Hay que ver a quién le hace más daño cada error, y esa es una decisión del municipio, no del modelo.

</details>

**6.** Este es el criterio para apagar un modelo de tarifas: "Si más del 25% de los pasajeros paga de más durante dos semanas seguidas, el equipo de datos lo apaga y avisa a Operaciones". Se cumple un viernes a las 6 de la tarde, y el equipo lo apaga. ¿Qué le falta al criterio?

- A) Decir qué responde la app mientras tanto, y cuándo se vuelve a encender.
- B) Decir cuántas semanas hay que esperar antes de apagarlo.
- C) Decir quién lo apaga, y a quién le tiene que avisar ese mismo día.
- D) Decir qué porcentaje de pasajeros es demasiado.

<details><summary>Respuesta</summary>

**A.** El criterio ya dice cuándo, cuánto y quién. No dice qué calcula la tarifa el viernes a las 6 y un minuto, ni cómo vuelve el modelo. Hace falta un respaldo que se haya probado hace poco, y una condición para volver, como dos semanas de prueba con menos de 5% de afectados.

</details>

## Entrega

El notebook del ejercicio 2 con la salida guardada, `retirada.py` y `criterio.json`. Agrega dos líneas: qué región está afectada y qué le dirías a la cooperativa.
