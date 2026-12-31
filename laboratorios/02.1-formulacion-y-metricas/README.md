# 02.1 Formulación de problemas de negocio y métricas de éxito

> Objetivo: convertir un problema de negocio en un problema de ciencia de datos, con una métrica de éxito medible y un umbral de decisión justificado por el costo del error.

**Lectura previa:** ["Introduction to Machine Learning Problem Framing"](https://developers.google.com/machine-learning/problem-framing/problem), Google. Lee "Understand the problem" y "Framing an ML problem".

**Referencia:** Designing Machine Learning Systems, Chip Huyen (2022), Cap. 2: Introduction to Machine Learning Systems Design.

## Contexto

"Mejorar la retención" no se puede entrenar ni evaluar. Una formulación completa responde estos puntos:

| Punto | Pregunta | Ejemplo |
|---|---|---|
| Unidad | ¿Sobre qué se predice? | Cada cliente activo |
| Target | ¿Qué valor concreto? | Cancela o no cancela |
| Horizonte | ¿Con cuánta anticipación? | En los próximos 30 días |
| Datos | ¿Qué se sabe en el momento de predecir? | Uso de los últimos 90 días |
| Métrica técnica | ¿Qué tan bien predice? | Recall y precisión |
| Línea base | ¿Contra qué se compara? | La regla que se usa hoy |
| Acción | ¿Qué se hace con la predicción? | Ofrecer un descuento |
| Umbral | ¿Desde qué valor se actúa? | El que cuesta menos en total |
| Métrica de éxito | ¿Valió la pena actuar? | Cancelaciones contra un grupo de control |

### Umbral

El modelo entrega una probabilidad y el umbral la convierte en una acción. Si lo bajas, encuentras más casos y también actúas sobre más personas que no lo necesitaban. Con el costo de cada error puedes comparar umbrales:

```
costo total = acciones × costo de la acción + casos no resueltos × costo del caso
```

### Grupo de control

Quienes superan el umbral ya tenían más riesgo que los demás. Comparar a los contactados con los no contactados mezcla el efecto de la acción con esa diferencia. Para medir el efecto, toma a los que superan el umbral y elige al azar a quiénes contactas.

## Ejercicio 1: cancelaciones en un servicio de streaming

Un servicio de streaming tiene 10 000 clientes y cada mes cancelan 600.

1. Completa los nueve puntos de la formulación.
2. Calcula el costo total de cada umbral y elige uno. La oferta cuesta 4 dólares por persona contactada y retiene a la mitad de los que iban a cancelar. Cada cliente que se va cuesta 60 dólares.

| Umbral | Contactados | De ellos, iban a cancelar |
|---|---|---|
| 70% | 300 | 240 |
| 50% | 900 | 450 |
| 30% | 2400 | 560 |
| 10% | 5200 | 595 |

3. El primer mes, cancela el 12% de los contactados y el 3% de los no contactados. Explica por qué eso no demuestra que la oferta hizo daño.
4. El segundo mes, el equipo toma 600 clientes que superan el umbral y contacta a 300 elegidos al azar. Cancelan 90 de los contactados y 135 de los no contactados. Calcula el efecto de la oferta.

## Ejercicio 2: formulación completa

Una universidad quiere ofrecer tutoría a estudiantes que podrían abandonar la carrera. Tiene notas, asistencia, créditos aprobados y pagos de los últimos ocho semestres. Hoy, cada coordinador llama a quienes reprueban dos materias. Hay cupo para 120 tutorías por semestre.

1. Completa los nueve puntos de la formulación.
2. Marca qué datos se conocen al inicio del semestre y cuáles llegarían demasiado tarde.
3. Escribe cómo formarías el grupo de control con 200 estudiantes que superan el umbral y 120 cupos.
4. Escribe una métrica de éxito mal planteada para este caso y di qué error tiene.

## Ejercicio 3: umbral según el costo

Una empresa mantiene 5000 ascensores y cada mes fallan 200. Un modelo estima cuáles van a fallar. Una visita preventiva cuesta 50 dólares y evita el 80% de las fallas que iban a ocurrir en los ascensores visitados. Cada falla cuesta 900 dólares.

| Umbral | Visitas | De ellas, iban a fallar |
|---|---|---|
| 60% | 90 | 70 |
| 40% | 220 | 130 |
| 20% | 600 | 175 |
| 5% | 2100 | 195 |

1. Calcula el costo total de cada umbral y el de no hacer visitas. Elige uno.
2. Repite el cálculo si la visita sube a 120 dólares. Di si cambia tu decisión.
3. La empresa solo puede hacer 300 visitas al mes. Di qué umbral usarías con esa restricción.
4. El gerente compara: fallaron el 8% de los ascensores visitados y el 2% de los no visitados. Quiere cancelar el programa. Responde en tres líneas y propón cómo medirlo el próximo mes.

## Preguntas

**1.** Una cadena de gimnasios pierde socios cada mes y quiere que renueven. Puede llamar a 300 socios al mes para ofrecerles una clase gratis. ¿Qué formulación permite decidir a quién llamar y saber si la llamada sirvió?

- A) Predecir quién no va a renovar en 60 días, llamar a los 300 de mayor riesgo y medir cuántos de ellos renuevan.
- B) Predecir la satisfacción de cada socio, llamar a los 300 menos satisfechos y medir si su satisfacción sube.
- C) Predecir quién no va a renovar en 60 días, sortear a quién llamar entre los de mayor riesgo y comparar.
- D) Predecir quién va a aceptar la clase gratis, llamar a los 300 con mayor probabilidad y medir cuántos la aceptan.

<details><summary>Respuesta</summary>

**C.** Si solo mides a los que llamaste, no sabes cuántos habrían renovado sin la llamada. Aceptar la clase gratis o estar más satisfecho no es renovar: un socio puede aceptar la clase y cancelar igual.

</details>

**2.** Un hospital usa un modelo para decidir a qué pacientes hacerles un segundo examen. El examen cuesta 20 dólares y no molesta al paciente. Si no se detecta la enfermedad a tiempo, el paciente puede morir. ¿Qué umbral conviene?

- A) Uno alto, para que el examen se haga solo a quienes seguramente están enfermos y no se gaste de más.
- B) Uno bajo, porque dejar pasar a un enfermo cuesta más que un examen innecesario.
- C) Uno de 50%, porque es el punto en que los dos errores tienen la misma probabilidad de ocurrir.
- D) Uno bajo, porque así disminuyen a la vez los enfermos sin detectar y los exámenes innecesarios.

<details><summary>Respuesta</summary>

**B.** Bajar el umbral detecta a más enfermos y también aumenta los exámenes innecesarios: los dos errores no bajan juntos. Aquí se acepta el error barato para evitar el que puede costar una vida.

</details>

**3.** Una tienda evalúa dos umbrales para una campaña. Con 40% contacta a 500 clientes, y 200 de ellos iban a dejar de comprar. Con 20% contacta a 1500, y 260 iban a dejar de comprar. Cada contacto cuesta 3 dólares y cada cliente que iba a irse y se contacta ahorra 40. ¿Qué umbral conviene?

- A) El de 40%, porque acierta en 40 de cada 100 contactos y el otro en 17.
- B) El de 20%, porque ahorra 10 400 dólares y el de 40% solo ahorra 8000.
- C) El de 20%, porque retiene a 60 clientes más y cada uno vale 40 dólares.
- D) El de 40%, porque deja 6500 dólares netos y el de 20% deja 5900.

<details><summary>Respuesta</summary>

**D.** Con 40%: 200 × 40 − 500 × 3 = 6500. Con 20%: 260 × 40 − 1500 × 3 = 5900. Los 60 clientes adicionales ahorran 2400 dólares y contactarlos cuesta 3000. La precisión más alta coincide aquí con la mejor decisión, pero no la demuestra: hay que hacer la cuenta.

</details>

**4.** Una empresa de telefonía llamó a los clientes con mayor riesgo de irse, según su modelo. Se fue el 20% de ellos. Entre los demás clientes, a los que no llamó, se fue el 6%. El gerente concluye que la llamada molesta a la gente. ¿Qué le respondes?

- A) Que no se puede saber: los dos grupos ya tenían un riesgo distinto antes de la llamada.
- B) Que la llamada funcionó: el modelo separó bien a los grupos y sin ella se habría ido más del 20%.
- C) Que tiene razón: la diferencia es de 14 puntos, demasiado grande para que sea una casualidad.
- D) Que hay que comparar a esos clientes con ellos mismos, antes y después de la llamada, para medir el efecto.

<details><summary>Respuesta</summary>

**A.** Era esperable que se fueran más clientes del grupo de mayor riesgo, con llamada o sin ella. Para medir el efecto hay que sortear a quién se llama entre clientes con un riesgo parecido. Decir que "sin ella se habría ido más" también es una suposición.

</details>

**5.** Un hotel quiere predecir, el día en que se hace la reserva, si el huésped la va a cancelar. Tiene el historial de los dos últimos años. ¿Qué columna del historial no puede usar el modelo?

- A) Los días que faltan entre la reserva y la llegada.
- B) La cantidad de reservas que el huésped canceló antes.
- C) La fecha en que el huésped pidió el reembolso.
- D) El canal por el que se hizo la reserva.

<details><summary>Respuesta</summary>

**C.** El reembolso ocurre después de cancelar, así que el día de la reserva esa fecha no existe. En el historial sí está, y por eso el modelo parecería perfecto. Las cancelaciones anteriores sí se conocen ese día.

</details>

**6.** Un supermercado mejora 10% la precisión de su modelo de recomendaciones. Tres meses después, las ventas no cambiaron. ¿Qué explicación es compatible con estos datos?

- A) El modelo recomienda mejor lo que la gente ya iba a comprar, y no cambia ninguna compra.
- B) El modelo llegó a su límite, así que conviene reemplazarlo por una regla que cueste menos.
- C) Las ventas van a subir después, porque el cliente tarda en notar que las recomendaciones mejoraron.
- D) La precisión está mal calculada, porque una mejora técnica de 10% siempre termina subiendo las ventas.

<details><summary>Respuesta</summary>

**A.** La métrica técnica dice qué tan bien predice el modelo. La de negocio dice si alguien decidió algo distinto. Recomendar leche a quien compra leche todas las semanas acierta siempre y no vende nada más.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. En el ejercicio 3 deja escritas las cuentas.
