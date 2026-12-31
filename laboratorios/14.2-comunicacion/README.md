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

Si dices "el recall bajó de 0.74 a 0.28", quien decide no sabe qué hacer con eso. Si dices "el fraude nos cuesta 2359 dólares por semana y antes costaba 867", sí. Para llegar a esa cifra, suma lo que cuestan los dos errores y compárala con una semana normal o con la regla de hoy.

Uno de los dos errores casi siempre se olvida: el cliente bueno al que le bloqueas el pago, o el paciente que recibe una visita que no necesitaba.

### Diapositiva para decidir

1. Título con la conclusión y una cifra.
2. Qué pasa.
3. Qué recomiendas.
4. Qué necesitas de esa persona: dinero, gente o un permiso, y para cuándo.
5. Qué riesgo queda.

### Informe técnico

Tiene cinco partes: problema, datos, método, resultados y limitaciones. Alguien que no te conoce tiene que poder repetir lo que hiciste. Escribe también las limitaciones y cómo afectan al resultado. Si solo tienes una semana de prueba, dilo.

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

**1.** Vas a presentar un modelo de demanda a la gerente de una cadena de farmacias. Tiene que decidir si lo usa para hacer los pedidos. ¿Qué título le pones a la diapositiva?

- A) "El modelo de demanda ayuda a tomar mejores decisiones sobre los pedidos".
- B) "Comparación de tres modelos de demanda para mejorar los pedidos de las farmacias".
- C) "El error del modelo bajó de 22% a 14% en la validación de los últimos seis meses".
- D) "Pedir con el modelo evita botar 31 000 dólares al año en medicinas vencidas".

<details><summary>Respuesta</summary>

**D.** Dice la conclusión en la unidad con que ella decide. El 14% es correcto y la obliga a preguntar cuánto es eso en dinero. El último título no dice cuánto ni qué hacer.

</details>

**2.** Tu diapositiva dice que un modelo de fraude ahorra 50 000 dólares al año. Esa cifra cuenta solo los fraudes que ahora se detectan. El modelo también envía a revisión 9000 pagos buenos al año, y cada revisión cuesta 4 dólares. ¿Qué corriges?

- A) La cifra: el ahorro neto es de 86 000 dólares, porque revisar pagos también evita fraudes.
- B) El modelo: subo el umbral hasta que no revise ningún pago bueno y mantengo los 50 000.
- C) La cifra: el ahorro neto es de 14 000 dólares, y ese es el número que va en el título.
- D) Nada en el título: agrego en las notas que hay un costo de revisión, por si alguien pregunta.

<details><summary>Respuesta</summary>

**C.** 50 000 − 9000 × 4 = 14 000. Quien aprueba necesita la cifra completa. Si descubre el costo después, deja de confiar en el resto. Subir el umbral hasta no revisar pagos buenos también dejaría pasar fraudes.

</details>

**3.** Mediste el modelo con tres semanas de ventas y ninguna tiene un feriado. La gerencia lo quiere usar en diciembre. ¿Dónde lo dices?

- A) En el informe técnico, porque la gerencia necesita la decisión y no los detalles de la prueba.
- B) En un correo después de la aprobación, junto con el plan para medir diciembre.
- C) En la reunión, solo si preguntan, porque mencionarlo quita fuerza a la recomendación.
- D) En la diapositiva, en una línea junto a la recomendación, y con más detalle en el informe.

<details><summary>Respuesta</summary>

**D.** La gerencia asume ese riesgo y tiene que conocerlo antes de aprobar. Se puede decir junto con la propuesta: empezar en noviembre, o usar diciembre con una persona que revise los pedidos.

</details>

**4.** Presentas los resultados de un modelo durante diez minutos. Al final, el director pregunta: "¿Y qué quieres que haga?". ¿Qué faltó?

- A) Una explicación más simple del modelo, para que el director entienda cómo predice.
- B) Más evidencia: con otra comparación entre modelos, la decisión habría sido evidente.
- C) Una recomendación con lo que necesitas de él: qué aprobar, cuánto cuesta y para cuándo.
- D) Un resumen al final, que repita los resultados más importantes de los diez minutos.

<details><summary>Respuesta</summary>

**C.** Un resultado no dice qué hacer. "Aprobar 4000 dólares para probarlo en dos sucursales desde el 1 de marzo" se puede aceptar, rechazar o negociar. Conviene decirlo al inicio y usar el resto del tiempo para sostenerlo.

</details>

**5.** Un gráfico de barras compara el acierto de dos modelos: 96.1% y 97.3%. El eje empieza en 96%, y la segunda barra se ve trece veces más alta. ¿Qué cambias?

- A) Empiezo el eje en 0, y explico en el título qué significa la diferencia.
- B) Mantengo el eje en 96%, y agrego una nota que avise que no empieza en 0.
- C) Mantengo el eje en 96%, porque con el eje en 0 las dos barras se verían iguales.
- D) Cambio las barras por dos gráficos de pastel, para que se vea la parte que falla.

<details><summary>Respuesta</summary>

**A.** En una barra, el ojo compara el largo. Si con el eje en 0 se ven iguales, es porque la diferencia es pequeña. Si importa, se explica con palabras o con el error: pasar de 3.9% a 2.7% son 12 errores menos por cada 1000 casos.

</details>

**6.** Un modelo de cobranza va a reemplazar la regla de hoy. Las pérdidas bajan de 90 000 a 60 000 dólares al año. De los 2000 clientes que sí iban a pagar, la regla llama por error a 300, y el modelo llamaría a 500. ¿Qué le dices a la gerencia?

- A) Que las pérdidas bajan una tercera parte, y que los detalles de las llamadas están en el informe técnico.
- B) Que no conviene, porque el modelo llama por error a 200 clientes más.
- C) Que el modelo se equivoca menos que la regla en los dos tipos de error.
- D) Que las pérdidas bajan 30 000 dólares, y que las llamadas a clientes que sí iban a pagar suben de 15% a 25%.

<details><summary>Respuesta</summary>

**D.** La gerencia tiene que ver lo que gana y lo que cuesta: 300 / 2000 = 15% y 500 / 2000 = 25%. Con las dos cifras puede decidir si acepta más llamadas a cambio de 30 000 dólares. Si escondes la segunda, la va a descubrir cuando los clientes se quejen.

</details>

## Entrega

`informe.md`, `diapositiva.md`, los dos notebooks con la salida guardada y los dos gráficos.
