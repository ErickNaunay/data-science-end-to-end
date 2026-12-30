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

**1.** Una cadena de gimnasios quiere que sus socios renueven. ¿Qué formulación conecta mejor el problema con una decisión?

- A) Predecir la satisfacción de cada socio, mostrarla en un tablero y revisar el promedio mensual.
- B) Predecir si un socio no renueva en 60 días, llamarlo y comparar con socios elegibles no llamados.
- C) Predecir si un socio no renueva en 60 días, llamarlo y medir la renovación de los que fueron llamados.
- D) Predecir cuántas visitas hará cada socio el próximo mes y medir el error de esa estimación.

<details><summary>Respuesta</summary>

**B.** Tiene target, horizonte, acción y un grupo comparable. Medir solo a los llamados no dice cuántos habrían renovado sin la llamada.

</details>

**2.** Un hospital usa un modelo para decidir a quién hacerle un examen adicional. El examen cuesta 20 dólares y no molesta al paciente. No detectar la enfermedad puede costarle la vida. ¿Qué umbral corresponde?

- A) Uno alto, para que los exámenes se hagan solo a quienes seguramente están enfermos.
- B) Uno de 50%, porque es el punto donde los dos errores pesan lo mismo.
- C) Uno bajo, porque así disminuyen a la vez los falsos positivos y los falsos negativos.
- D) Uno bajo, aceptando más exámenes innecesarios para dejar pasar menos enfermos.

<details><summary>Respuesta</summary>

**D.** El falso negativo cuesta muchísimo más que el falso positivo. Bajar el umbral reduce falsos negativos y aumenta falsos positivos: los dos no bajan a la vez.

</details>

**3.** Con umbral 40% una campaña contacta a 500 personas y 200 iban a comprar menos. Con 20% contacta a 1500 y 260 iban a comprar menos. Contactar cuesta 3 dólares y cada caso resuelto ahorra 40. Todos los casos contactados se resuelven. ¿Cuál conviene?

- A) El de 40%, porque deja 6500 dólares netos contra 5900.
- B) El de 20%, porque resuelve 60 casos más que el de 40%.
- C) El de 20%, porque su ahorro bruto de 10 400 dólares es mayor.
- D) El de 40%, porque su precisión de 40% es la más alta posible.

<details><summary>Respuesta</summary>

**A.** Con 40%: 200 × 40 − 500 × 3 = 6500. Con 20%: 260 × 40 − 1500 × 3 = 5900. Los 60 casos adicionales ahorran 2400 y cuestan 3000.

</details>

**4.** Una empresa contactó a los clientes con riesgo alto. Canceló el 20% de ellos, contra el 6% del resto. ¿Qué concluyes sobre la campaña?

- A) Aumentó las cancelaciones en 14 puntos y conviene suspenderla.
- B) Funcionó, porque el modelo separó bien a los dos grupos.
- C) Nada todavía, porque los grupos tenían riesgos distintos desde el inicio.
- D) No tuvo efecto, porque los dos grupos cancelaron en alguna medida.

<details><summary>Respuesta</summary>

**C.** El modelo eligió a los de mayor riesgo. Hace falta asignar al azar la campaña entre clientes con riesgo parecido.

</details>

**5.** ¿Qué variable no puede entrar al modelo que predice, el día de la reserva, si un huésped va a cancelar?

- A) La cantidad de reservas anteriores del huésped.
- B) El número de días entre la reserva y la llegada.
- C) El canal por el que llegó la reserva.
- D) La fecha en que el huésped pidió el reembolso.

<details><summary>Respuesta</summary>

**D.** El reembolso ocurre después de la cancelación. El día de la reserva ese dato no existe, y si está en el historial el modelo va a parecer perfecto.

</details>

**6.** Un modelo de recomendación mejora su precisión 10%. Las ventas no cambian. ¿Qué explicación es posible?

- A) La precisión está mal calculada, porque siempre se mueve igual que las ventas.
- B) La métrica técnica subió, pero las recomendaciones no cambian lo que la gente compra.
- C) Hace falta esperar, porque 10% de precisión equivale a 10% de ventas con retraso.
- D) El modelo debe reemplazarse por una regla, porque ya no puede mejorar más.

<details><summary>Respuesta</summary>

**B.** La métrica técnica dice qué tan bien predice. La de negocio dice si actuar valió la pena. Puede recomendar justo lo que el cliente ya iba a comprar.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. En el ejercicio 3 deja escritas las cuentas.
