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

### Definir el target

El modelo aprende lo que dice el historial. Si marcas como "canceló" a todos los que dejaron de pagar un mes, también cuentas a quienes cambiaron de tarjeta y volvieron. El modelo va a buscar a esas personas, aunque no se hayan ido. Antes de entrenar, escribe qué cuenta como un caso y qué no, y revisa a mano algunos ejemplos.

### Umbral

El modelo da una probabilidad, por ejemplo 35% de que un cliente cancele. El umbral dice desde qué probabilidad haces algo. Si lo bajas, encuentras más clientes que iban a cancelar, y también contactas a más clientes que no se iban a ir. Para comparar umbrales, calcula cuánto cuesta cada uno:

```
costo total = acciones × costo de la acción + casos no resueltos × costo del caso
```

Si la acción solo cuesta cuando te equivocas, cuenta los dos errores:

```
costo total = casos que se escapan × su costo + acciones de más × su costo
```

Cada vez que cambia uno de los costos, vuelve a calcular la tabla. El umbral que convenía antes puede dejar de convenir.

### Grupo de control

Los clientes que superan el umbral ya tenían más riesgo de irse. Si comparas a los que contactaste con todos los demás, no sabes si la diferencia es por la oferta o por ese riesgo. Para saberlo, toma solo a los que superan el umbral y sortea a quién contactas. Los que no salieron en el sorteo son el grupo de control.

```
efecto = cancelan en el grupo de control (%) − cancelan entre los contactados (%)
```

### Una estimación no es dinero ganado

Si un modelo encuentra clientes que pagan 100 000 dólares al mes, ese es el máximo que podrías conservar. Lo que conservas depende de que haya una acción, de que llegue a tiempo y de que funcione. Eso solo se sabe con un grupo de control.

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

**1.** Una cadena de gimnasios pierde socios cada mes. Puede llamar a 300 socios al mes para ofrecerles una clase gratis. ¿Cuál de estos planes te dice a quién llamar y también si la llamada sirvió?

- A) Predecir quién va a aceptar la clase gratis. Llamar a los 300 más probables y contar cuántos la aceptan.
- B) Predecir qué tan satisfecho está cada socio. Llamar a los 300 menos satisfechos y ver si mejoran.
- C) Predecir quién no va a renovar en 60 días. Entre los de mayor riesgo, sortear a quién se llama y comparar.
- D) Predecir quién no va a renovar en 60 días. Llamar a los 300 de mayor riesgo y contar cuántos renuevan.

<details><summary>Respuesta</summary>

**C.** Si llamas a todos los de mayor riesgo, no sabes cuántos habrían renovado sin la llamada. Con el sorteo tienes dos grupos parecidos: uno recibió la llamada y el otro no. Aceptar la clase gratis o estar más satisfecho no es lo mismo que renovar.

</details>

**2.** Un modelo estima la probabilidad de que un paciente esté enfermo. El hospital tiene que decidir desde qué probabilidad le hace un segundo examen: ese es el umbral. El examen cuesta 20 dólares y no molesta al paciente. Si la enfermedad no se detecta a tiempo, el paciente puede morir. ¿El umbral debe ser alto o bajo?

- A) 50%, porque ahí los dos errores tienen la misma probabilidad.
- B) Bajo, porque dejar pasar a un enfermo es mucho peor que hacer un examen de más.
- C) Alto, para hacer el examen solo a los que seguramente están enfermos.
- D) Bajo, porque así hay menos enfermos sin detectar y también menos exámenes de más.

<details><summary>Respuesta</summary>

**B.** Con un umbral bajo se detecta a más enfermos y también se hacen más exámenes a personas sanas. No se pueden bajar los dos errores a la vez. Aquí conviene aceptar el error que cuesta 20 dólares.

</details>

**3.** Una clínica llama a los pacientes que podrían faltar a su cita. El modelo da la probabilidad de que falten, y la clínica llama a los que pasan un umbral. Con los datos del mes pasado, cada umbral habría dado esto:

| Umbral | Faltas que nadie evitó | Llamadas a pacientes que sí iban a ir |
|---|---|---|
| 20% | 40 | 600 |
| 40% | 90 | 150 |
| 60% | 160 | 30 |

Una falta cuesta 50 dólares. Una llamada de más costaba 5, y con el nuevo proveedor va a costar 10. ¿Qué umbral conviene ahora?

- A) El de 20%, porque es el que deja pasar menos faltas.
- B) El de siempre, porque la tabla no cambió.
- C) El de 40%, porque cuesta 6000 dólares y es el más barato de los tres.
- D) El de 60%, porque con ese se hacen menos llamadas de más a otros pacientes.

<details><summary>Respuesta</summary>

**C.** Con llamadas de 10 dólares: 20% cuesta 40 × 50 + 600 × 10 = 8000, 40% cuesta 90 × 50 + 150 × 10 = 6000 y 60% cuesta 160 × 50 + 30 × 10 = 8300. Antes, con llamadas de 5, el más barato era el de 20%, con 5000. La tabla es la misma, pero al cambiar el costo de un error cambia el umbral.

</details>

**4.** Una empresa de telefonía llamó a los clientes con mayor riesgo de irse, según su modelo. Se fue el 20% de ellos. A los demás clientes no los llamó, y se fue el 6%. El gerente dice que la llamada molesta a la gente. ¿Tiene razón?

- A) No se puede saber, porque los que recibieron la llamada ya tenían más riesgo de irse.
- B) Sí, porque la diferencia es de 14 puntos y eso es demasiado grande para ser casualidad.
- C) No se puede saber hasta comparar a esos clientes antes y después de la llamada.
- D) No, porque sin la llamada se habría ido más del 20%.

<details><summary>Respuesta</summary>

**A.** Los dos grupos eran distintos desde el inicio, así que era normal que se fueran más del primero. Decir que sin la llamada se habrían ido más también es suponer. Para saberlo hay que tomar clientes con el mismo riesgo y sortear a quién se llama.

</details>

**5.** Una tienda en línea tiene dos modelos que predicen qué clientes van a dejar su carrito sin pagar. El primero responde mientras el cliente sigue en la página y encuentra a 60 de cada 100. El segundo encuentra a 75 de cada 100, pero responde al día siguiente. El descuento que funciona solo se puede mostrar en la página. ¿Cuál usas?

- A) El segundo, porque encuentra a más clientes, y les envío el descuento por correo.
- B) El primero, porque responde cuando todavía puedes hacer algo.
- C) Los dos juntos, y muestro el descuento cuando los dos estén de acuerdo.
- D) Ninguno, hasta que el primero también encuentre a 75 de cada 100.

<details><summary>Respuesta</summary>

**B.** Una predicción sirve si llega antes de la decisión. Al día siguiente, el cliente ya se fue y el descuento que funciona no se puede mostrar. El segundo modelo acierta más y aquí no cambia nada. Puede servir para otra acción, y habría que medir si esa acción funciona.

</details>

**6.** Un supermercado mejora 10% la precisión de su modelo de recomendaciones. Tres meses después, vende lo mismo que antes. ¿Qué pudo pasar?

- A) Falta tiempo, porque los clientes tardan en notar que las recomendaciones mejoraron.
- B) La precisión está mal calculada, porque si sube, las ventas también suben.
- C) El modelo recomienda cosas que la gente ya iba a comprar.
- D) El modelo ya no puede mejorar, y conviene cambiarlo por una regla más barata.

<details><summary>Respuesta</summary>

**C.** Si a alguien que compra leche todas las semanas le recomiendas leche, siempre aciertas y no vendes nada más. La precisión mide si el modelo adivina. Las ventas miden si la recomendación cambió algo.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. En el ejercicio 3 deja escritas las cuentas.
