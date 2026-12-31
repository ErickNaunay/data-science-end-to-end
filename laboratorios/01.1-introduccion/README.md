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

Empieza por la regla. Si resuelve el problema, no necesitas un modelo. Si no lo resuelve, te sirve para comparar: el modelo tiene que ser mejor que ella.

### Tipos de análisis

| Tipo | Pregunta | Ejemplo en una tienda |
|---|---|---|
| Descriptivo | ¿Qué pasó? | Cuánto vendió cada local el mes pasado |
| Diagnóstico | ¿Por qué pasó? | Qué locales explican la caída |
| Predictivo | ¿Qué va a pasar? | Cuánto va a vender cada local la próxima semana |
| Prescriptivo | ¿Qué conviene hacer? | Cuánto comprar para no quedarse sin producto ni botar lo que sobra |

### Quién hace cada parte

| Rol | De qué se encarga |
|---|---|
| Data engineer | De que los datos lleguen completos y a tiempo |
| Analytics engineer | De convertirlos en tablas con pruebas y documentación, que todos usan igual |
| Data analyst | De responder preguntas del negocio con esas tablas |
| Data scientist | De formular el problema, entrenar modelos y medir si sirven |
| ML engineer | De publicar el modelo y vigilar que siga funcionando |

En una empresa pequeña, una persona cubre varios roles.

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

**1.** Un banco entrenó un modelo de fraude con las transferencias de enero y lo probó con las de febrero. Detecta 8 de cada 10 fraudes. Cada lunes, un analista corre el notebook y le manda la lista de cuentas sospechosas al equipo de pagos, que aprueba transferencias todos los días. ¿El modelo ya está en producción?

- A) Sí, porque se probó con datos posteriores a los que usó para entrenar.
- B) No, porque un modelo que deja pasar 2 de cada 10 fraudes no se puede usar en un banco.
- C) Sí, porque el equipo de pagos recibe la lista cada semana y decide con ella.
- D) No. Es un experimento con buen resultado: depende de una persona y la lista llega tarde.

<details><summary>Respuesta</summary>

**D.** La prueba está bien hecha y muestra que el modelo puede servir. El problema es la entrega: la lista del lunes no ayuda con una transferencia del jueves. Si el analista se enferma, no hay lista. Y nadie revisa si el modelo sigue acertando.

</details>

**2.** Una tienda en línea quiere enviar un cupón a los clientes que podrían dejar de comprar. Hoy no hace nada con ellos. Un analista propone entrenar un modelo. Su jefa propone empezar con una regla: enviar el cupón a quien lleva 60 días sin comprar. ¿Por qué conviene empezar por la regla?

- A) Porque va a encontrar a los mismos clientes que el modelo.
- B) Porque cuesta poco y deja un resultado con el que después puedes comparar el modelo.
- C) Porque una regla no hay que revisarla después, y un modelo sí.
- D) Porque los clientes que reciben el cupón sirven como ejemplos de clientes perdidos.

<details><summary>Respuesta</summary>

**B.** Si la regla ya recupera a la mitad de los clientes, el modelo tiene que valer la pena por la otra mitad. Una regla también se vigila, porque los hábitos de compra cambian. Y recibir un cupón no significa haber abandonado la tienda: ese ejemplo le enseñaría algo falso al modelo.

</details>

**3.** Una aseguradora recibe 50 cartas de reclamo al día, escritas en texto libre. Quiere enviar cada una al área que corresponde: autos, salud, hogar o vida. Tiene 30 cartas con el área correcta anotada por una persona. ¿Qué probarías primero?

- A) Un LLM con las cuatro áreas descritas en el prompt. Le creo si dice que está seguro.
- B) Una regla que envíe cada carta según la palabra que más se repite, porque no tiene costo por llamada.
- C) Un LLM con las cuatro áreas descritas en el prompt. Con las 30 cartas mido cuántas veces acierta.
- D) Una red neuronal entrenada con las 30 cartas anotadas, porque es la opción que mejor aprende del texto.

<details><summary>Respuesta</summary>

**C.** Hay texto libre y casi ningún ejemplo para entrenar, así que un LLM es un buen inicio, y con 50 cartas al día el costo es bajo. Las 30 cartas no alcanzan para entrenar, pero sí para medir. Que el modelo diga estar seguro no demuestra que acierte.

</details>

**4.** Una empresa de transporte usa desde hace seis meses un modelo que sugiere el precio de cada envío. El servicio responde rápido y nunca ha fallado. Los vendedores ven el precio en su pantalla y lo usan, pero dicen que los clientes ya no lo aceptan. ¿Qué le falta a este sistema?

- A) Despliegue: el precio aparece en la pantalla, pero no llega a tiempo para usarlo.
- B) Datos: el servicio responde tan rápido porque no está consultando datos nuevos.
- C) Requisito de negocio: la empresa no definió quién usa el precio ni para qué.
- D) Monitoreo: nadie compara los precios sugeridos con los que los clientes están aceptando.

<details><summary>Respuesta</summary>

**D.** El servicio funciona y los vendedores usan el precio. Lo que falta es alguien que mida cada semana si el precio sigue siendo bueno. Por eso la empresa se enteró por las quejas.

</details>

**5.** Una cadena de farmacias recibe cuatro pedidos de su gerencia. ¿Para cuál hace falta un modelo que prediga?

- A) Mostrar qué productos se vencieron el mes pasado y cuánto dinero se perdió en cada local.
- B) Explicar por qué un local vende 20% menos desde que cambió su horario de atención.
- C) Estimar cuántas unidades de cada producto se van a vender la próxima semana en cada local.
- D) Decidir cuántas unidades comprar, según la demanda estimada y el costo de que se venzan.

<details><summary>Respuesta</summary>

**C.** Predecir es responder qué va a pasar. Los productos vencidos describen el pasado y la caída del local hay que diagnosticarla. Decidir cuánto comprar viene después: usa la predicción y le suma los costos.

</details>

**6.** En una cadena de tiendas, Ventas y Finanzas calculan el margen de forma distinta. La empresa quiere una sola tabla con el margen, con pruebas y documentación, para que los dos equipos la usen. ¿Quién la construye?

- A) El data analyst, que responde las preguntas de cada equipo con un reporte.
- B) El data engineer, que trae los datos desde las cajas de cada tienda.
- C) El analytics engineer, que convierte los datos en tablas que otros equipos usan.
- D) El ML engineer, que publica los modelos y vigila cómo responden.

<details><summary>Respuesta</summary>

**C.** El problema es que no hay una definición común del margen. Escribirla una sola vez, en una tabla con pruebas, es el trabajo del analytics engineer. El data engineer hace que los datos lleguen y el data analyst usa la tabla. En una empresa pequeña, una sola persona puede hacer los tres trabajos.

</details>

## Entrega

Los ejercicios 2 y 3 en un archivo `ejercicios-<tu-nombre>.md`, dentro de esta carpeta en tu fork. Si todavía no usas Git, créalo desde la página de GitHub con **Add file → Create new file**.
