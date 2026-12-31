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

### Tipos de análisis

| Tipo | Pregunta | Ejemplo en una tienda |
|---|---|---|
| Descriptivo | ¿Qué pasó? | Cuánto vendió cada local el mes pasado |
| Diagnóstico | ¿Por qué pasó? | Qué locales explican la caída |
| Predictivo | ¿Qué va a pasar? | Cuánto se va a vender la próxima semana |
| Prescriptivo | ¿Qué conviene hacer? | Cuánto comprar, según esa venta y los costos |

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

**1.** Un banco entrenó un modelo de fraude con las transferencias de enero y lo evaluó con las de febrero: detecta 8 de cada 10 fraudes. Cada lunes, un analista corre el notebook y envía la lista de cuentas sospechosas al equipo de pagos, que aprueba transferencias todos los días. ¿Qué descripción del proyecto es más precisa?

- A) Es un sistema en producción, porque el modelo se evaluó con datos posteriores a los que usó para entrenar.
- B) Es un sistema en producción, porque el equipo de pagos recibe la lista cada semana y decide con ella.
- C) Es un experimento con buen resultado: falta automatizar la entrega y vigilar si el modelo sigue acertando.
- D) Es un experimento fallido, porque deja pasar 2 de cada 10 fraudes y un banco no puede aceptar ese error.

<details><summary>Respuesta</summary>

**C.** La evaluación está bien hecha y muestra que el modelo podría servir. El problema es la entrega: una lista de los lunes no ayuda con una transferencia del jueves. Además, depende de que una persona corra el notebook y nadie mide si el modelo sigue acertando.

</details>

**2.** Una tienda en línea quiere enviar un cupón a los clientes que podrían dejar de comprar. Hoy no hace nada con ellos. Un analista propone entrenar un modelo. Su jefa propone empezar con una regla: enviar el cupón a quien lleva 60 días sin comprar. ¿Cuál es el mejor argumento a favor de empezar por la regla?

- A) Cuesta poco, puede resolver una parte del problema y deja un resultado contra el cual comparar el modelo.
- B) Una vez validada con el historial, no necesita monitoreo, mientras que un modelo pierde precisión con el tiempo.
- C) Genera las etiquetas para entrenar el modelo, porque quien recibe el cupón queda marcado como cliente perdido.
- D) Encuentra a los mismos clientes que el modelo, porque el tiempo sin comprar explica casi todos los abandonos.

<details><summary>Respuesta</summary>

**A.** Si la regla recupera a la mitad de los clientes, el modelo tiene que justificar su costo con la otra mitad. Una regla también se vigila, porque los hábitos de compra cambian. Y recibir un cupón no significa haber abandonado la tienda: esa etiqueta sería falsa.

</details>

**3.** Una aseguradora recibe 50 cartas de reclamo al día, escritas en texto libre. Quiere enviar cada una al área que corresponde: autos, salud, hogar o vida. Tiene 30 cartas con el área correcta anotada por una persona. ¿Qué conviene probar primero?

- A) Un LLM con las cuatro áreas descritas en el prompt, y aceptar sus respuestas si el modelo dice estar seguro.
- B) Un LLM con las cuatro áreas descritas en el prompt, y medir su acierto con las 30 cartas anotadas.
- C) Una red neuronal entrenada con las 30 cartas anotadas, porque es la opción que mejor aprende del texto.
- D) Una regla que envíe cada carta según la palabra que más se repite, porque no tiene costo por llamada.

<details><summary>Respuesta</summary>

**B.** Hay texto libre y casi ningún ejemplo para entrenar, así que un LLM es un buen inicio, y con 50 cartas al día el costo es bajo. Las 30 cartas no alcanzan para entrenar, pero sí para medir. Que el modelo diga estar seguro no demuestra que acierte.

</details>

**4.** Una empresa de transporte usa desde hace seis meses un modelo que sugiere el precio de cada envío. El servicio responde en 50 milisegundos y nunca ha fallado. Los vendedores reciben el precio en su pantalla y lo usan, pero dicen que los clientes ya no lo aceptan. ¿Qué pieza le falta a este sistema?

- A) Monitoreo: nadie compara los precios sugeridos con los que el mercado está aceptando.
- B) Infraestructura de datos: el servicio responde tan rápido porque no está consultando datos nuevos.
- C) Requisito de negocio: no se definió quién usa el precio ni qué hace la empresa con él.
- D) Despliegue: el precio llega a la pantalla, pero no hay una forma de que el vendedor lo reciba a tiempo.

<details><summary>Respuesta</summary>

**A.** El servicio funciona y los vendedores usan el precio, así que hay despliegue y hay un uso definido. Lo que no existe es una medición del error con datos recientes. Que responda rápido no dice nada sobre la calidad del precio.

</details>

**5.** Una cadena de farmacias recibe cuatro pedidos de su gerencia. ¿Cuál se resuelve con un modelo predictivo?

- A) Explicar por qué un local vende 20% menos desde que cambió su horario de atención.
- B) Estimar cuántas unidades de cada producto se van a vender la próxima semana en cada local.
- C) Decidir cuántas unidades comprar, según la demanda estimada y el costo de que se venzan.
- D) Mostrar qué productos se vencieron el mes pasado y cuánto dinero se perdió en cada local.

<details><summary>Respuesta</summary>

**B.** Predecir es responder qué va a pasar. Los productos vencidos describen el pasado y la caída del local pide un diagnóstico. Decidir cuánto comprar es prescriptivo: usa la predicción como entrada y le agrega costos.

</details>

**6.** Dos equipos trabajan en detectar spam. El primero sube el F1 de 0.81 a 0.84 en un conjunto de datos público. El segundo mantiene un F1 de 0.79, con correos que cambian cada semana, y su modelo responde en 100 milisegundos. La gerencia pregunta por qué el segundo equipo "tiene un modelo peor". ¿Qué respondes?

- A) Es peor, y conviene reemplazarlo por el del primero, porque un F1 más alto significa menos errores en producción.
- B) Es peor por ahora: le falta entrenar más, y cuando lo haga va a alcanzar el 0.84 del primer equipo.
- C) Es mejor, porque un modelo que ya está en producción siempre vale más que uno que se mide con datos públicos.
- D) No son comparables: cada equipo midió con datos distintos y el segundo tiene límite de tiempo.

<details><summary>Respuesta</summary>

**D.** Los dos F1 se midieron con datos distintos, así que no se pueden comparar. El segundo equipo tiene además otras metas: responder rápido y mantenerse cuando los correos cambian. Para saber cuál es mejor habría que medir los dos modelos con los mismos correos recientes.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. Si todavía no usas Git, créalo desde la página de GitHub con **Add file → Create new file**.
