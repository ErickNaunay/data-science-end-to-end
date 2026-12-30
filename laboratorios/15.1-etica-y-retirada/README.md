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

**1.** Un modelo de contratación no usa el género. Aun así elige a la mitad de mujeres que de hombres con el mismo perfil. ¿Qué es lo más probable?

- A) Que otras columnas, como la universidad o los años sin trabajar, lo reemplazan.
- B) Que el género sí está en los datos con otro nombre de columna.
- C) Que el modelo aprendió el género de los nombres de las columnas.
- D) Que la muestra es grande y la diferencia es azar.

<details><summary>Respuesta</summary>

**A.** El modelo aprende de decisiones pasadas y encuentra variables parecidas. El género se guarda aparte para poder medirlo.

</details>

**2.** El error total es 4%. En la región Norte es 33%, con 6 casos. ¿Qué escribes?

- A) Que el modelo discrimina a la región Norte.
- B) Que no hay evidencia suficiente en el Norte y hay que juntar más casos.
- C) Que el modelo funciona bien en todas las regiones.
- D) Que se quita la región Norte del reporte.

<details><summary>Respuesta</summary>

**B.** Son 2 errores en 6 casos. Puede ser azar o un problema real. Ninguna de las dos cosas se puede afirmar.

</details>

**3.** El costo del modelo pasó el límite una semana y la siguiente volvió a la normalidad. El criterio pide 3 semanas. ¿Qué haces?

- A) Retirarlo, porque ya pasó el límite.
- B) Subir el límite para que no vuelva a pasar.
- C) Reentrenarlo con los datos de esa semana.
- D) Revisar esa semana y seguir midiendo, sin apagarlo.

<details><summary>Respuesta</summary>

**D.** La persistencia separa un problema de una semana rara. Subir el límite después de verlo le quita sentido al criterio.

</details>

**4.** Se apaga el modelo de precios y entra la regla de hace dos años. Los reclamos se duplican. ¿Qué parte del criterio falló?

- A) El reemplazo, porque nadie comprobó que la regla siguiera sirviendo.
- B) La condición, porque la métrica estaba mal elegida.
- C) La persistencia, porque se esperó demasiado.
- D) Los responsables, porque nadie avisó a tiempo.

<details><summary>Respuesta</summary>

**A.** El respaldo también envejece. Se mide con la misma frecuencia y los mismos casos que el modelo.

</details>

**5.** Dos barrios tienen 10% y 30% de incidentes. Un puntaje calibrado da más falsas alarmas en el segundo. Alguien pide igualar las falsas alarmas y también los casos perdidos. ¿Qué respondes?

- A) Que se logra con un modelo con más capacidad.
- B) Que se logra quitando la columna del barrio.
- C) Que con esas proporciones no se puede sin perder la calibración, y hay que elegir cuál igualar.
- D) Que se logra con el mismo umbral en los dos barrios.

<details><summary>Respuesta</summary>

**C.** Es un resultado matemático: con distinta proporción de positivos, un puntaje calibrado no iguala los dos errores salvo que acierte siempre. La conversación útil es quién paga cada error y cuál es peor.

</details>

**6.** Una versión nueva cumple la métrica en los mismos datos con que se entrenó. ¿Puede volver a producción?

- A) Sí, porque cumple la condición de regreso.
- B) Sí, si la gerencia lo aprueba por escrito.
- C) No, porque un modelo retirado no vuelve nunca.
- D) No, tiene que cumplirla en un periodo que no vio al entrenar.

<details><summary>Respuesta</summary>

**D.** Es la misma regla de cualquier promoción. Con los datos de entrenamiento casi todo modelo se ve bien.

</details>

## Entrega

El notebook del ejercicio 2 con la salida guardada, `retirada.py` y `criterio.json`. Agrega dos líneas: qué región está afectada y qué le dirías a la cooperativa.
