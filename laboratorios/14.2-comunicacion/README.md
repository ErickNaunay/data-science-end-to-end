# 14.2 Comunicación de resultados

> Objetivo: escribir el mismo resultado para el equipo de datos y para quien decide, cada uno con lo que necesita.

**Lectura previa:** ["Communicating quality, uncertainty and change"](https://analysisfunction.civilservice.gov.uk/policy-store/communicating-quality-uncertainty-and-change/), Government Analysis Function, Reino Unido. Lee "Communicating quality, uncertainty and change" y "Plain language and transparency".

**Referencias:**

- [The next chapter in analytics: data storytelling (MIT Sloan)](https://mitsloan.mit.edu/ideas-made-to-matter/next-chapter-analytics-data-storytelling)
- Designing Machine Learning Systems, Chip Huyen (2022), Cap. 11: The Human Side of Machine Learning

## Contexto

### Dos documentos

| | Informe técnico | Diapositiva para decidir |
|---|---|---|
| Quién lo lee | Otro equipo de datos | Quien aprueba, paga o detiene |
| Pregunta | ¿Lo puedo repetir y creer? | ¿Qué hago ahora? |
| Números | Métrica, intervalo y tamaño de la muestra | Dólares, personas, horas |
| Gráfico | Con ejes, referencia y n | Una idea, con la conclusión en el título |
| Extensión | Las secciones que hagan falta | Una página |

### De la métrica a dólares

"El recall bajó de 0.74 a 0.28" no pide ninguna decisión. "El fraude cuesta 2359 dólares por semana y antes costaba 867" sí. Se calcula con el costo de los dos errores, y se compara con lo normal o con la regla que existe hoy.

El segundo error casi siempre se olvida: el cliente bueno al que se le bloquea el pago, o el paciente que recibe una visita que no necesitaba.

### Diapositiva para decidir

1. Título con la conclusión y una cifra.
2. Qué pasa.
3. Qué recomiendas.
4. Qué necesitas de esa persona: dinero, gente o un permiso, y para cuándo.
5. Qué riesgo queda.

### Informe técnico

Problema, datos, método, resultados y limitaciones. Alguien que no te conoce tiene que poder repetirlo. Las limitaciones van escritas, con su efecto. Si solo tienes una semana de prueba, lo dices.

## Ejercicio 1: el fraude para dos audiencias

**Notebook:** [`dos_audiencias.ipynb`](./starter/ejercicio1/dos_audiencias.ipynb).

1. Suma el costo de los dos errores (`TODO 1`).
2. Calcula cuánto cuesta de más un mes si nada cambia (`TODO 2`).
3. Expresa el efecto en los clientes buenos (`TODO 3`).
4. Revisa el gráfico técnico.
5. Convierte el otro gráfico en uno para decidir: título (`TODO 4`) y color (`TODO 5`).

Con eso arma en clase la diapositiva para la gerente de pagos.

## Ejercicio 2: informe técnico

**Carpeta:** [`ejercicio2/`](./starter/ejercicio2/). Calculas en `informe_tecnico.ipynb` y escribes en `informe.md`.

1. Calcula el MAE de tres modelos de tarifa.
2. Calcula el intervalo de la mejora.
3. Encuentra el grupo donde el modelo recomendado es peor.
4. Dibuja el gráfico.
5. Escribe el informe, con cinco secciones y 350 palabras como máximo.

## Ejercicio 3: una diapositiva para decidir

**Carpeta:** [`ejercicio3/`](./starter/ejercicio3/). Calculas en `para_decidir.ipynb` y escribes en `diapositiva.md`.

1. Calcula el costo de una regla de visitas.
2. Compara la regla de hoy con la del modelo.
3. Calcula el ahorro anual y las visitas adicionales.
4. Dibuja el gráfico, con la conclusión en el título.
5. Escribe la diapositiva, con 90 palabras como máximo.

La última celda de los ejercicios 2 y 3 dice `OK` o `revisa` por cada paso.

## Preguntas

**1.** ¿Cuál es el mejor título para la gerente de una cadena de farmacias?

- A) "Pedir con el modelo evita botar 31 000 dólares de medicinas al año".
- B) "Resultados del modelo de demanda, versión 3".
- C) "El MAPE bajó de 22% a 14% en validación cruzada".
- D) "Comparación de tres algoritmos de pronóstico".

<details><summary>Respuesta</summary>

**A.** Dice la conclusión en la unidad que ella maneja. Los otros la obligan a preguntar qué significa.

</details>

**2.** Presentas un ahorro de 50 000 dólares al año. La cuenta solo incluye los fraudes que ya no pasan. ¿Qué falta?

- A) El nombre del algoritmo y sus hiperparámetros.
- B) La curva ROC de los dos modelos.
- C) El costo de los pagos buenos que ahora se revisan.
- D) El número de columnas que usa el modelo.

<details><summary>Respuesta</summary>

**C.** Un modelo puede detectar más fraude revisando a la mitad de los clientes. El ahorro neto resta el costo del otro error.

</details>

**3.** La prueba tiene 3 semanas y ninguna es feriado. ¿Dónde lo escribes?

- A) En ningún lado, porque debilita el resultado.
- B) Solo en una nota para el equipo de datos.
- C) En un correo, después de la aprobación.
- D) En las limitaciones del informe y en el riesgo de la diapositiva.

<details><summary>Respuesta</summary>

**D.** Quien decide asume ese riesgo y tiene que conocerlo. En la diapositiva es una línea, y en el informe va con detalle.

</details>

**4.** El director pregunta: "¿y qué quieres que haga?". ¿Qué faltó en la diapositiva?

- A) Más gráficos para sostener el resultado.
- B) La recomendación y lo que necesitas de él.
- C) La explicación de cómo aprende el modelo.
- D) Una comparación con otras empresas.

<details><summary>Respuesta</summary>

**B.** Una decisión necesita una acción, un responsable y una fecha. El resultado solo no la contiene.

</details>

**5.** Un gráfico de barras compara 96.1% y 97.3% con el eje desde 96%. ¿Qué problema tiene?

- A) Que usa barras y los porcentajes piden un pastel.
- B) Que le faltan los decimales en el eje.
- C) Que la segunda barra parece varias veces más alta que la primera.
- D) Que los dos valores deberían tener el mismo color.

<details><summary>Respuesta</summary>

**C.** En una barra se compara el largo, así que el eje empieza en 0. Si la diferencia importa, escríbela en el título.

</details>

**6.** El modelo recomendado mejora el promedio y empeora en los viajes de tarifa fija. ¿Qué haces en el informe?

- A) Mostrar el resultado por grupo y decir qué se hará con ese grupo.
- B) Reportar solo el promedio, porque es la métrica acordada.
- C) Quitar los viajes de tarifa fija de la prueba.
- D) Esperar a que alguien lo pregunte en la reunión.

<details><summary>Respuesta</summary>

**A.** Si lo encuentra otro, se pierde la confianza en todo lo demás. La solución puede ser simple: usar 70 dólares en esas rutas.

</details>

## Entrega

`informe.md`, `diapositiva.md`, los dos notebooks con la salida guardada y los dos gráficos.
