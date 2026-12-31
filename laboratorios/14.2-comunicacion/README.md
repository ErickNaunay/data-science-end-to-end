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

### Qué gráfico usar

| Quieres mostrar | Usa |
|---|---|
| Un cambio en el tiempo | Una línea |
| Una comparación entre categorías | Barras, con el eje desde 0 |
| La relación entre dos números | Puntos |
| Una cifra que decide | El número, grande y con su unidad |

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

**1.** Vas a presentar un modelo de demanda a la gerente de una cadena de farmacias. Tiene que decidir si lo usa para hacer los pedidos. ¿Con qué título empieza la diapositiva?

- A) "Comparación de tres modelos de demanda para mejorar los pedidos de las farmacias".
- B) "El modelo de demanda ayuda a tomar mejores decisiones sobre los pedidos".
- C) "Pedir con el modelo evita botar 31 000 dólares al año en medicinas vencidas".
- D) "El error del modelo bajó de 22% a 14% en la validación de los últimos seis meses".

<details><summary>Respuesta</summary>

**C.** Dice la conclusión en la unidad con que ella decide. El 14% es correcto y la obliga a preguntar cuánto es eso en dinero. El último título no dice cuánto ni qué hacer.

</details>

**2.** Tu diapositiva dice que un modelo de fraude ahorra 50 000 dólares al año. La cuenta suma los fraudes que ahora se detectan. El modelo también envía a revisión 9000 pagos buenos al año, y cada revisión cuesta 4 dólares. ¿Qué corriges?

- A) La cifra: el ahorro neto es de 14 000 dólares, y ese es el número que va en el título.
- B) Nada en el título: agrego en las notas que hay un costo de revisión, por si alguien pregunta.
- C) La cifra: el ahorro neto es de 86 000 dólares, porque revisar pagos también evita fraudes.
- D) El modelo: subo el umbral hasta que no revise ningún pago bueno y mantengo los 50 000.

<details><summary>Respuesta</summary>

**A.** 50 000 − 9000 × 4 = 14 000. Quien aprueba necesita la cifra completa. Si descubre el costo después, deja de confiar en el resto. Subir el umbral hasta no revisar pagos buenos también dejaría pasar fraudes.

</details>

**3.** Mediste el modelo con tres semanas de ventas y ninguna tiene un feriado. La gerencia lo quiere usar en diciembre. ¿Dónde lo dices?

- A) En la reunión, solo si preguntan, porque mencionarlo quita fuerza a la recomendación.
- B) En la diapositiva, en una línea junto a la recomendación, y con más detalle en el informe.
- C) En el informe técnico, porque la gerencia necesita la decisión y no los detalles de la prueba.
- D) En un correo después de la aprobación, junto con el plan para medir diciembre.

<details><summary>Respuesta</summary>

**B.** La gerencia asume ese riesgo y tiene que conocerlo antes de aprobar. Se puede decir junto con la propuesta: empezar en noviembre, o usar diciembre con una persona que revise los pedidos.

</details>

**4.** Presentas los resultados de un modelo durante diez minutos. Al final, el director pregunta: "¿Y qué quieres que haga?". ¿Qué faltó?

- A) Una recomendación con lo que necesitas de él: qué aprobar, cuánto cuesta y para cuándo.
- B) Una explicación más simple del modelo, para que el director entienda cómo predice.
- C) Más evidencia: con otra comparación entre modelos, la decisión habría sido evidente.
- D) Un resumen al final, que repita los resultados más importantes de los diez minutos.

<details><summary>Respuesta</summary>

**A.** Un resultado no dice qué hacer. "Aprobar 4000 dólares para probarlo en dos sucursales desde el 1 de marzo" se puede aceptar, rechazar o negociar. Conviene decirlo al inicio y usar el resto del tiempo para sostenerlo.

</details>

**5.** Un gráfico de barras compara el acierto de dos modelos: 96.1% y 97.3%. El eje empieza en 96%, y la segunda barra se ve trece veces más alta. ¿Qué cambias?

- A) Mantengo el eje en 96%, porque con el eje en 0 las dos barras se verían iguales.
- B) Empiezo el eje en 0, y explico en el título qué significa la diferencia.
- C) Cambio las barras por dos gráficos de pastel, para que se vea la parte que falla.
- D) Mantengo el eje en 96%, y agrego una nota que avise que no empieza en 0.

<details><summary>Respuesta</summary>

**B.** En una barra, el ojo compara el largo. Si con el eje en 0 se ven iguales, es porque la diferencia es pequeña. Si importa, se explica con palabras o con el error: pasar de 3.9% a 2.7% son 12 errores menos por cada 1000 casos.

</details>

**6.** Quieres mostrar cómo cambió cada semana el error del modelo durante un año, y en qué semana se actualizó. ¿Qué gráfico eliges?

- A) Un gráfico de barras con el error promedio antes y después de la actualización.
- B) Una tabla con las 52 semanas, y la fila de la actualización en otro color.
- C) Un gráfico de dispersión con el error de cada semana y el número de predicciones.
- D) Una línea con las 52 semanas y una marca vertical en la semana de la actualización.

<details><summary>Respuesta</summary>

**D.** La línea muestra la forma del cambio: si fue de golpe, de a poco o si ya venía bajando. Dos barras esconden si el error mejoraba desde antes. La tabla tiene los datos y obliga a buscarlos.

</details>

## Entrega

`informe.md`, `diapositiva.md`, los dos notebooks con la salida guardada y los dos gráficos.
