# Semana 15, Sesión 1: Ética operativa y criterios de retirada de modelos

> Objetivo de la sesión: argumentar bajo qué criterios operativos y éticos el modelo de tu proyecto, u otro caso real discutido en clase, debería ajustarse o retirarse de producción.

**Lectura previa de esta sesión:** ["AI Model Lifecycle Management: From Development to Decommissioning"](https://blog.cognitiveview.com/ai-model-lifecycle-management-from-development-to-decommissioning/), CognitiveView.

**Referencia de esta sesión:** *Designing Machine Learning Systems*, Cap. 11: The Human Side of Machine Learning.

## Requisitos antes de esta sesión

Nada nuevo que instalar. Los dos ejercicios usan los datos de noviembre de la Semana 13: los viajes con la tarifa estimada y la cobrada, y los pagos con sus contracargos.

## Antes de empezar

A partir de la lectura previa:

**¿En qué fases divide el artículo la vida de un modelo? ¿Qué dice sobre cuándo hay que retirarlo y qué hay que hacer al retirarlo?**

La gestión del ciclo de vida de un modelo suele dividirse en definición del problema/diseño, preparación de datos y entrenamiento, validación y aprobación, despliegue en producción, monitoreo y mantenimiento continuo, y finalmente **retirada (*decommissioning*)**. Según el enfoque de gestión del ciclo de vida (CognitiveView), un modelo debe retirarse cuando su desempeño se degrada de forma persistente, queda obsoleto frente a cambios del negocio o datos, es reemplazado por una versión superior o deja de cumplir normas regulatorias o éticas; al retirarlo hay que desactivar el servicio con un reemplazo definido, notificar a los afectados, archivar artefactos/registros para auditoría y documentar la causa.

**El artículo dice que un modelo se retira cuando queda obsoleto o deja de cumplir una norma. ¿Alcanza eso para decidir, un lunes cualquiera, si el modelo de tu proyecto se apaga?**

No alcanza: esa descripción es demasiado vaga para operar un lunes. Para decidir en producción hace falta un criterio cuantitativo escrito de antemano con métricas concretas (desempeño, costo, equidad por grupo), umbrales exactos, número de períodos consecutivos (esperando madurez de etiquetas), qué reemplaza al modelo al apagarlo y quién toma la decisión.

## Pregunta de apertura

La sesión pasada te pregunté bajo qué condición apagarías el modelo de tu proyecto, y quién tendría que enterarse. Escribe tu respuesta de entonces, o la de hoy si cambió.

Hoy la preciso con las reglas completas de [`docs/criterio_retirada.md`](../proyecto_aplicado/docs/criterio_retirada.md): apagaría `grantmatch-laboratorios` si en dos cortes semanales maduros seguidos la Average Precision confirmada por curación cae a la línea base o menos (`<= 0,2000` en la muestra funcional) o el costo supera 1,5× la referencia, y abriría revisión por equidad si algún grupo con al menos 30 publicaciones (p. ej. proyectos interdisciplinarios o sin campo) sufre más del doble de omisiones que el global. Deciden el líder de proyecto y dirección de curación (a propuesta técnica), y se entera todo el equipo técnico, curación y usuarios del catálogo.

## Ejercicio 1: el criterio de la tarifa, en código

Carpeta: [`starter/ejercicio1/`](./starter/ejercicio1/). [`tarifas_noviembre.csv`](./starter/ejercicio1/tarifas_noviembre.csv) son los mismos 1156 viajes de la sesión pasada. [`criterio_retirada.py`](./starter/ejercicio1/criterio_retirada.py) aplica, semana por semana, un criterio escrito en las constantes del principio: cuándo se reentrena el modelo, cuándo se apaga y qué zonas hay que revisar. Los 4 `TODO`: el ajuste, el retiro, las zonas y la decisión.

```
python criterio_retirada.py
```

**Respuesta 1 (TODO 1 y 2):** el 47% de los pasajeros pagó más de 20% sobre lo estimado en la semana del 16 de noviembre. ¿Apagarías el modelo esa misma semana, o esperarías a la siguiente? ¿Qué pierdes en cada caso?

Con la regla predefinida (`SEMANAS_SEGUIDAS = 2`), la semana del 16 de noviembre activa `ajustar` (MAE 4,292 > 1,755) pero aún no `retirar`; se espera una segunda semana para confirmar que no fue una anomalía puntual. Si apagas de inmediato en la primera semana, corres el riesgo de desactivar el modelo ante un evento transitorio y perder estimaciones útiles; si esperas una semana más, aceptas otra semana de sobrecobros (en la del 23/11 volvió a ser 46,4 %, 239 viajes) con más reclamos antes de apagarlo.

**Respuesta 2 (TODO 3):** antes del aumento del 16 de noviembre, el modelo parecía funcionar: solo 4.4% de los pasajeros pagaba más de 20% sobre lo estimado. ¿Crees que eso vale igual para todas las zonas de origen? ¿Cuál esperas que esté peor, y por qué?

No vale igual para todas las zonas: los barrios con menos viajes en entrenamiento o mayor variabilidad de tráfico suelen sufrir errores mayores que las rutas estandarizadas (como JFK o Queens, con `0,0 %`). Al ejecutar `criterio_retirada.py`, antes del `2026-11-16` el promedio total fue `0,044` (`4,4 %`), pero **`Harlem`** (39 viajes) alcanzó **`0,103` (`10,3 %`)**, más del doble del promedio global (`> 0,088`), siendo la única zona que cumple la condición de revisión con ≥ 30 viajes.

**Respuesta 3 (TODO 4):** la tabla final dice `ajustar` en la semana del 16 y `retirar` en la del 23. ¿Qué tiene que pasar el día que el script dice `retirar`? ¿Qué ve el pasajero en la app a partir de ese momento?

El día que dice `retirar` (`2026-11-23`), el equipo desactiva la versión 1 en producción y conmuta inmediatamente al reemplazo acordado (por ejemplo, una fórmula simple basada en la tarifa oficial vigente del taxímetro por distancia estimada más tarifa fija JFK, o mostrar un rango orientativo con aviso de tarifa según taxímetro). El pasajero deja de ver una cifra puntual desactualizada que le promete USD 4 menos de lo que pagará y pasa a ver el rango/estimación de contingencia transparente mientras se valida una nueva versión.

## Durante el ConcepTest

**Tu voto, antes de discutir en pareja** (A, B, C o D):

Pendiente de la votación individual en clase. Las opciones A–D no están en el enunciado.

**Tu razonamiento:**

Pendiente del enunciado y de la opción elegida en clase.

**Después de discutir en pareja, ¿cambiaste de voto? ¿Por qué?**

Pendiente de discusión en pareja.

## Ejercicio 2: el criterio del fraude

Solo o en pareja. Carpeta: [`starter/ejercicio2/`](./starter/ejercicio2/). Los pagos de noviembre de la Semana 13, con un archivo nuevo, [`tarjetas.csv`](./starter/ejercicio2/tarjetas.csv), que dice si cada tarjeta es nacional o extranjera. Hoy es 14 de diciembre. [`criterio_fraude.py`](./starter/ejercicio2/criterio_fraude.py) tiene los mismos pasos del Ejercicio 1, con el recall en vez del MAE, el costo semanal de la Semana 14 en vez de los pasajeros que pagan de más, y el origen de la tarjeta en vez de la zona. Los pasos 1 a 3 tienen `TODO`. Los pasos 4 (la decisión) y 5 (nuevo: las semanas que todavía no se pueden juzgar) solo tienen un comentario. Resuelve y corre `python comprobar.py` hasta que los cinco pasos digan `OK`; después, `python criterio_fraude.py`.

**Respuesta 1:** ¿qué decisión te dio la semana del 23 de noviembre? ¿Por qué el script no la juzga todavía, si su recall ya está calculado?

Al `2026-12-14`, la semana del `2026-11-23` dio **`esperar`** (`madura = False`), aunque mostraba 66 fraudes confirmados, recall `0,394` y costo USD `1.717`. No se juzga todavía porque su domingo (`2026-11-29`) más los 21 días de demora máxima de contracargos recién vencen el `2026-12-20`; tanto el recall como el costo son provisionales e incompletos (de hecho, USD 1.717 quedaba justo debajo de `2 × 867 = 1.734` solo porque faltaban contracargos por llegar).

**Respuesta 2:** ¿qué origen de tarjeta te salió para revisar? Ponlo en la unidad de quien paga: de cada 100 compras legítimas de ese grupo, ¿a cuántas el sistema las manda a revisión? ¿Y en el total?

Salió **`extranjera`** (`244` pagos legítimos antes del `2026-11-16`). En la unidad de quien paga: de cada 100 compras legítimas con **tarjeta extranjera**, el sistema manda a revisión **`9,8`** (casi 10 de cada 100), frente a **`3,5`** de cada 100 en el total (y `2,9` de cada 100 en tarjetas nacionales).

**Respuesta 3:** ese grupo aparece en las semanas en que el modelo funcionaba bien: el recall era 0.77 y 0.74. ¿Ajustar, retirar o seguir igual? ¿Quién tendría que decidirlo, y qué necesita saber?

No retiraría de inmediato un modelo que sí detecta el 74–77 % del fraude global, pero tampoco seguiría igual: elegiría **ajustar** (revisar calibración, features o umbrales diferenciados/reentrenamiento para reducir falsas alarmas sobre clientes con tarjeta extranjera). Debe decidirlo el equipo de producto/operaciones de fraude junto con cumplimiento y ciencia de datos, necesitando saber la tasa real de fraude en tarjetas extranjeras, el costo de fricción/abandono de clientes legítimos retenidos y cuánto recall se sacrificaría al corregir esa brecha.

**Si terminas antes:** cambia `HOY` a `"2026-12-21"` y corre de nuevo. ¿Qué cambia en la semana del 23, y por qué una semana de espera cambió la decisión?

Evaluando con `hoy = "2026-12-21"` (sin dejar alterada la constante oficial `HOY = "2026-12-14"`), la semana del `2026-11-23` pasa a `madura = True`, los fraudes confirmados suben de `66` a `82`, el recall queda en `0,402`, el costo sube de USD `1.717` a **`USD 2.056`** (superando `1.734` por segunda semana seguida junto a USD `2.359` de la semana del 16) y la decisión cambia de **`esperar`** a **`retirar`**. Una semana de espera completó la ventana de 21 días de contracargos y reveló los 16 fraudes adicionales que faltaban por confirmarse.

## Ejercicio 3: el criterio de retirada de tu proyecto

Usa tu proyecto en [`psets/proyecto/`](../../psets/README.md). Esta vez no hay plantilla.

### Entregable: `docs/criterio_retirada.md`

- **Qué reemplaza al modelo** si se apaga: la línea base de tu PSet 3, una regla o el proceso de antes, y qué pierde quien usa las predicciones mientras tanto.
- **Las condiciones**, cada una con su respuesta (revisar, ajustar o retirar), una métrica que tu monitoreo ya registra (la de desempeño, la de deriva o una de sistema), el umbral, cuántos períodos seguidos tiene que cumplirse y por qué ese número.
- **Al menos una condición por grupo:** el grupo de tus datos donde un error del modelo cae sobre alguien distinto (una zona, un tipo de cliente, un producto), con su métrica desagregada y el mínimo de casos para juzgarlo. Si en tu proyecto ninguno aplica, explica por qué.
- **Qué riesgo justifica cada condición:** operativo (lo que cuesta un error) o ético (a quién perjudica y si puede reclamar).
- **Quién decide y quién se entera** en cada respuesta, y qué tiene que cumplir una versión nueva para volver a producción.
- **Lo que tu criterio no ve:** una situación en que el modelo empeora sin que ninguna condición se cumpla.

**¿Qué condición de tu criterio se hubiera cumplido ya, con los datos de tu monitoreo de las Semanas 13 y 14?**

Con los escenarios simulados en `monitoreo/simular_deriva.py` (Semana 14-01) y las reglas de [`docs/criterio_retirada.md`](../proyecto_aplicado/docs/criterio_retirada.md):
- En la simulación de **deriva de datos** (`PSI antiguedad = 0,6388 > 0,45`), se habría disparado la condición de **`revisar`** (1 corte), sin retirar porque la AP subió a `0,3808`.
- En la simulación de **deriva conceptual** (`AP = 0,0454 <= 0,2000`, por debajo de la línea base), el primer corte maduro habría disparado **`ajustar`** y el segundo corte maduro consecutivo habría disparado **`retirar`**.

**¿En qué grupo de tus datos el error del modelo perjudica más, y por qué ese y no otro?**

Perjudica más a las publicaciones **interdisciplinarias (`afinidad_campo == "distinto"`)**, a las publicaciones **sin metadato de campo (`desconocido`, 97,5 % en la muestra funcional)** y a **equipos pequeños o áreas poco representadas**: como el modelo actual solo usa antigüedad, conteo de autores y coincidencia exacta de campo, tiende a dar menor prioridad a trabajos cuyos vínculos reales no coinciden en nombre de campo o salen del patrón histórico mayoritario, reduciendo su visibilidad en reportes de financiamiento sin que los investigadores tengan forma de notarlo ni reclamar.

## Antes de la próxima sesión

**Sin lectura nueva.** La próxima sesión es el Laboratorio Integrador II: el recorrido de las Semanas 8 a 15 (warehouse en DuckDB, entrenamiento, registro, predicción por lotes, monitoreo y criterio de retirada) en un solo proyecto, sobre reservas de hotel. Llega con MLflow respondiendo en tu Codespace (`bash .devcontainer/mlflow-server.sh` desde la raíz si no responde). El PSet 4 vence ese día.
