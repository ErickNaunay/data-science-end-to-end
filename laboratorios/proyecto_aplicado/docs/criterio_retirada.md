# Criterio de retirada y ética operativa — GrantMatch (laboratorios)

Este criterio define las reglas medibles para revisar, ajustar o retirar el modelo local `grantmatch-laboratorios` (bosque limitado v1, evaluado sobre la muestra funcional de 7.700 pares / 400 publicaciones; los umbrales absolutos deberán recalibrarse al entrenar sobre `pares_train.parquet` 2017–2024 sin tocar el registro `champion` del proyecto grupal).

## 1. Reemplazo en caso de retirada

Si el modelo se apaga o se retira de producción semanal:
- **Reemplazo inmediato (rollback):** volver a la versión anterior verificada en MLflow (`python -m servicio.promover <v_anterior>` + `exportar.py`) si existe una versión estable.
- **Reemplazo sin versión válida (fallback a regla / línea base):** ordenar candidatos mediante una regla determinista transparente (coincidencia exacta de campo académico `afinidad_campo == "igual"`, luego menor antigüedad positiva del financiamiento `0 <= antiguedad <= 5` y orden cronológico), equivalente al proceso manual asistido por filtros.
- **Qué pierde quien usa las predicciones mientras tanto:** el equipo de curación pierde la ganancia de ordenamiento del top-3 (de `25,6 %` hacia el nivel de referencia `20,0 %` medido en la muestra funcional), aumentando las horas de revisión por vínculo confirmado, pero evita recibir un ranking invertido o sesgado por deriva conceptual.

## 2. Condiciones operativas y umbrales

Las decisiones siguen prioridad estricta: **`retirar` > `ajustar` > `revisar` > `mantener`**, y toda métrica dependiente de etiquetas confirmadas por curación solo se juzga en **cortes semanales maduros** (esperando la ventana de revisión de curación; en los cortes aún abiertos la decisión es `esperar`).

| Condición | Respuesta | Métrica monitoreada | Umbral | Períodos seguidos | Justificación de períodos y riesgo |
|---|---|---|---|---:|---|
| Fallo de infraestructura o contrato | **Revisar / Retirar si persiste** | `errores_servidor` (≥500) o `errores_validacion` (422) en `/metricas` | `errores_servidor > 0` o `422 > 5 %` del lote | 1 corte (inmediato) | **Riesgo operativo:** un lote roto entrega listas vacías o incompletas a curación e incumple la ventana de 24 h. |
| Deriva de entradas sin caída confirmada | **Revisar** | `psi` en `/deriva` (`antiguedad` o `afinidad_campo`) | `PSI > 0,45` (muestra funcional; recalibrar en datos completos) | 1 corte | **Riesgo operativo:** puede ser una nueva convocatoria inocua (como en la simulación donde PSI sube a 0,6388 y AP sube a 0,3808); un solo corte activa inspección de metadatos sin apagar. |
| Señal indirecta de silenciamiento | **Revisar** | `tasa_recomendacion` (`monitoreo/desempeno.py: resumen_proxy`) | Desvío > 25 % respecto a la referencia de validación | 2 cortes seguidos | **Riesgo operativo:** anticipa pérdida de cobertura antes de que maduren las etiquetas de curación; dos cortes filtran ruido semanal de volumen. |
| Degradación moderada de desempeño | **Ajustar (reentrenar)** | `ap` en cortes maduros (`monitoreo/desempeno.py: desempeno_confirmado`) | `AP < 0,80 × AP_referencia` (`< 0,2185` frente a `0,2731` en muestra funcional) | 1 corte maduro | **Riesgo operativo:** indica que el ranking pierde utilidad (posible deriva conceptual) y justifica recolectar etiquetas recientes y reentrenar. |
| Degradación severa o peor que la línea base | **Retirar** | `ap` en cortes maduros o costo operativo semanal (USD 20/omisión, USD 2/falsa alerta) | `AP <= 0,2000` (línea base) o costo > 1,5× referencia | 2 cortes maduros seguidos | **Riesgo operativo y de confianza:** un solo corte puede deberse a una semana atípica; dos cortes seguidos confirman que el modelo aporta menos que la base (como la deriva conceptual simulada con AP = `0,0454`) y desperdicia horas de curación. |

## 3. Condición por grupo (equidad y cobertura académica)

- **Grupos monitoreados:**
  1. **Disponibilidad de metadatos de campo (`afinidad_campo`: `igual`, `distinto`, `desconocido`):** publicaciones sin metadato de campo (`desconocido`, 97,5 % en la muestra funcional) o en investigación **interdisciplinaria** (`distinto`).
  2. **Área académica (`work_field_name`) y tamaño de coautoría (`authors_count` en grupos pequeños ≤ 3 autores vs. consorcios grandes).**
- **Regla de revisión por grupo:** en cortes maduros con al menos **`MINIMO_GRUPO = 30` publicaciones** (o ≥ 200 pares) por grupo, se dispara **`revisar` / `ajustar`** si la **tasa de omisión de vínculos reales (1 − recall)** o la **caída de AP** de un grupo supera en más de **2×** el promedio global (o si su `precisión@3` cae por debajo de la mitad del promedio global).
- **Riesgo ético que la justifica:** si el modelo sub-prioriza sistemáticamente publicaciones interdisciplinarias (`afinidad_campo == "distinto"`), áreas con menor representación histórica o equipos pequeños (≤ 3 autores), sus investigadores y agencias pierden visibilidad de impacto en evaluaciones y reportes de financiamiento, y normalmente no tienen forma de saber que un algoritmo omitió su vínculo ni un canal para reclamar.

## 4. Responsables, comunicación y condiciones de retorno

| Respuesta | Quién decide | Quién se entera | Acción operativa |
|---|---|---|---|
| **Revisar** | Responsable técnico de MLOps / ciencia de datos | Equipo técnico y coordinador de curación | Auditar entradas, metadatos faltantes y métricas por grupo; documentar hallazgo. |
| **Ajustar** | Responsable técnico junto con líder de producto/proyecto | Equipo técnico, curación y dirección del proyecto | Reentrenar con cortes maduros recientes, validar en `GroupKFold` por publicación y registrar nueva versión en MLflow. |
| **Retirar** | Líder de proyecto / dirección de curación (a propuesta técnica) | Todo el equipo técnico, curación y usuarios consumidores del catálogo | Ejecutar rollback o activar regla determinista; notificar el cambio en el reporte semanal. |

- **Condiciones para volver a producción:**
  1. Superar todas las pruebas automatizadas (`pytest laboratorios/proyecto_aplicado -v`) sin fuga por `work_key`.
  2. Superar en validación interna agrupada por publicación tanto la línea base (`AP > 0,2000` en muestra; o línea base de 2017–2024 en desarrollo completo) como la versión retirada, y no violar el límite de disparidad por grupo (`<= 2×` la tasa de error global en grupos con ≥ `MINIMO_GRUPO` casos).
  3. Validar en modo sombra o piloto controlado durante al menos un corte semanal maduro antes de mover `grantmatch-laboratorios@produccion` y exportar versión + artefacto.

## 5. Lo que este criterio no ve

- **Sesgo de confirmación por curación selectiva:** si curación solo revisa el top-3 que recomienda el modelo y casi nunca audita candidatos de posiciones bajas, los falsos negativos fuera del top-3 (especialmente en proyectos interdisciplinarios o programas nuevos) nunca llegan a `etiquetas_confirmadas.csv`; la AP aparente podría verse estable mientras el modelo deja de descubrir vínculos reales fuera de su propio filtro.
- **Deriva silenciosa en subgrupos pequeños (< `MINIMO_GRUPO`):** un campo emergente con menos de 30 publicaciones por período puede sufrir degradación total sin activar la regla por grupo para evitar ruido muestral.
- **Deriva conceptual durante la ventana de espera (1–4 semanas):** mientras los cortes están en estado `esperar`, un cambio brusco de reglas que no altere `P(X)` ni la tasa global de recomendación pasa desapercibido hasta que madura la revisión humana.
