# 01.1 Introducción al curso

> Objetivo: distinguir un experimento de un sistema en producción y decidir si un problema se resuelve con una regla, un modelo de machine learning o un LLM.

**Lectura previa:** ["The Root Causes of Failure for Artificial Intelligence Projects and How They Can Succeed"](https://www.rand.org/pubs/research_reports/RRA2680-1.html), RAND, 2024. Lee el resumen y la parte de la industria.

**Referencia:** Designing Machine Learning Systems, Chip Huyen (2022), Prefacio y Cap. 1: Overview of Machine Learning Systems.

## Contexto

Un modelo dentro de un notebook es un experimento. Para que sea un sistema necesita cuatro piezas:

| Pieza | Pregunta que responde |
|---|---|
| Requisito de negocio | ¿Quién usa la predicción y qué hace con ella? |
| Infraestructura de datos | ¿De dónde llegan los datos nuevos y cada cuánto? |
| Despliegue | ¿Cómo recibe la predicción quien la usa? |
| Monitoreo | ¿Cómo se sabe que sigue funcionando? |

### Regla, machine learning o LLM

| Opción | Cuándo conviene | Costo |
|---|---|---|
| Regla o consulta SQL | La lógica se puede escribir y casi no cambia | Bajo. Se explica en una frase |
| Machine learning | Hay historial con la respuesta y el patrón es difícil de escribir a mano | Datos etiquetados, entrenamiento y monitoreo |
| LLM | La entrada es texto libre y hay pocos ejemplos etiquetados | Se paga por llamada, responde más lento y puede inventar |

Empieza por la regla. Si alcanza, terminaste. Si no, queda como punto de comparación: el modelo tiene que ganarle a algo que ya existe.

## Ejercicio 1: cancelaciones de una app de suscripción

Una analista entrena un modelo que predice qué clientes van a cancelar. En su notebook acierta el 90% de las veces. Lo corre cuando alguien se lo pide y manda la lista por correo.

1. Revisa las cuatro piezas y di cuáles existen y cuáles faltan.
2. Para cada pieza que falta, escribe qué construirías.
3. Propón una regla que se pueda aplicar mañana, sin modelo.
4. Decide entre regla, machine learning y LLM para tres problemas de la misma empresa:
   - Avisar al cliente que su tarjeta vence este mes.
   - Predecir quién va a cancelar en los próximos 30 días.
   - Clasificar por motivo los comentarios que dejan al cancelar. Hay 200 comentarios y ninguno está etiquetado.

## Ejercicio 2: cuatro proyectos incompletos

Para cada proyecto, di qué pieza falta, qué frase del caso lo muestra y qué harías para completarla.

- **Hospital.** El modelo estima quién va a faltar a su cita y deja el resultado cada mañana en la agenda del personal. Se entrenó hace dos años. Nadie ha comparado sus predicciones con las citas reales desde entonces.
- **Supermercado.** El modelo predice la demanda de pan con datos que un practicante descarga a mano. La semana que el practicante estuvo de vacaciones, el modelo usó las ventas de la semana anterior.
- **Banco.** El modelo calcula cada noche la probabilidad de que un cliente acepte una tarjeta. La tabla existe y se actualiza. El área comercial no sabe qué hacer con ese número.
- **Aerolínea.** El modelo detecta equipaje que se va a perder. Tarda 40 minutos en responder y el avión sale en 25.

## Ejercicio 3: regla, machine learning o LLM

Para cada problema, elige una opción y defiéndela con el dato del caso que la sostiene. Escribe también la regla con la que compararías si elegiste un modelo.

| Problema | Datos disponibles |
|---|---|
| Bloquear una compra que supera el cupo de la tarjeta | Cupo y saldo de cada cliente |
| Estimar cuánto va a tardar una entrega | 300 000 entregas con su duración |
| Resumir en dos líneas las quejas de cada hotel | 5000 reseñas en texto, sin etiquetar |
| Detectar piezas defectuosas en una línea de producción | 80 000 fotos ya clasificadas por inspectores |

## Preguntas

**1.** Un equipo tiene un modelo de fraude validado con datos del mes siguiente al entrenamiento. Se corre desde un notebook. ¿Qué tienen?

- A) Un sistema en producción, porque la validación usó datos posteriores al entrenamiento.
- B) Un sistema en producción, siempre que el notebook corra una vez al día.
- C) Un experimento con buen resultado, al que le faltan datos, entrega y monitoreo.
- D) Un experimento fallido, porque ningún modelo de fraude se valida con un solo mes.

<details><summary>Respuesta</summary>

**C.** Validar bien dice que el modelo podría servir. Para que alguien lo use hacen falta datos que lleguen solos, una forma de entregar la predicción y alguien que vigile el resultado. Programar el notebook resuelve una de las tres cosas.

</details>

**2.** Una tienda quiere mandar un cupón a quienes no compran hace 60 días. Alguien propone entrenar un modelo. ¿Por qué conviene probar primero la regla?

- A) Cuesta poco, puede resolver parte del problema y deja contra qué comparar el modelo.
- B) Las reglas no necesitan revisión después de aplicarlas, a diferencia de los modelos.
- C) El modelo no puede usar la fecha de la última compra como variable de entrada.
- D) La regla genera por sí sola las etiquetas que el modelo necesita para entrenar.

<details><summary>Respuesta</summary>

**A.** Si la regla recupera a la mitad de los clientes, el modelo tiene que justificar su costo con la otra mitad. Una regla también se revisa: los hábitos de compra cambian.

</details>

**3.** Una aseguradora recibe 50 cartas de reclamo al día, en texto libre. Quiere saber a qué área enviarlas. Tiene 30 cartas etiquetadas. ¿Qué probarías primero?

- A) Una red neuronal entrenada desde cero con las 30 cartas etiquetadas.
- B) Un LLM con las áreas descritas en el prompt, medido contra las 30 etiquetas.
- C) Una regla que envíe todas las cartas al área que más recibe.
- D) Un modelo de regresión que estime el número de área de cada carta.

<details><summary>Respuesta</summary>

**B.** La entrada es texto y casi no hay ejemplos para entrenar. Con 50 cartas al día, el costo por llamada es bajo. Las 30 cartas etiquetadas sirven para medir, que es el uso que alcanza a justificar tan pocos datos.

</details>

**4.** Un modelo de precios responde en 50 milisegundos y no ha fallado una sola vez en seis meses. Los vendedores dicen que sus precios ya no sirven. ¿Qué pieza falta?

- A) Despliegue, porque los vendedores no están recibiendo la predicción.
- B) Infraestructura de datos, porque la respuesta llega demasiado rápido.
- C) Requisito de negocio, porque nadie definió quién usa los precios.
- D) Monitoreo, porque nadie compara los precios con lo que pasa en el mercado.

<details><summary>Respuesta</summary>

**D.** El servicio funciona y los vendedores usan el precio. Lo que no existe es una medición del error con datos recientes. Sin ella, el equipo se entera por las quejas.

</details>

**5.** ¿Cuál de estos problemas justifica más un modelo de machine learning?

- A) Estimar qué tan probable es que una máquina falle esta semana.
- B) Calcular el impuesto de una factura según el tipo de producto.
- C) Avisar cuando el inventario baja de 10 unidades.
- D) Rechazar un formulario que llega sin número de cédula.

<details><summary>Respuesta</summary>

**A.** El impuesto, el inventario mínimo y el campo obligatorio se escriben en una línea de código. La falla depende de muchas señales a la vez, y si hay historial de fallas el patrón se puede aprender.

</details>

**6.** Dos equipos resuelven el mismo problema. El primero sube el F1 de 0.81 a 0.84 en un dataset público. El segundo mantiene 0.79 en datos que cambian cada semana y responde en 100 milisegundos. ¿Qué diferencia explica esas prioridades?

- A) El primero trabaja con redes neuronales y el segundo con modelos lineales.
- B) El segundo todavía no termina de entrenar, por eso su métrica es menor.
- C) El primero compite en un benchmark fijo y el segundo sostiene un sistema en uso.
- D) El segundo no necesita métricas, porque lo que mide es solo la latencia.

<details><summary>Respuesta</summary>

**C.** En investigación los datos están fijos y se busca la mejor métrica. En producción importan además la latencia, el costo y que el resultado aguante cuando los datos cambian.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. Si todavía no usas Git, créalo desde la página de GitHub con **Add file → Create new file**.
