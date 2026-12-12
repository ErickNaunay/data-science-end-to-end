# Monitoreo en producción de GrantMatch (laboratorios)

Este plan distingue métricas medidas localmente sobre la muestra funcional y supuestos operativos propuestos para el despliegue semanal de GrantMatch (sin modificar la configuración del repositorio grupal).

## Tabla de métricas monitoreadas

| Métrica | Tipo | Fuente | Cuándo se conoce | Umbral de alerta |
|---|---|---|---|---|
| Peticiones y errores 422 (`errores_validacion`) | Sistema | `GET /metricas` (`servicio/api.py`) | En tiempo real por corte | > 1 % de peticiones del lote o cambio súbito por esquema roto |
| Errores de servidor (`errores_servidor`, HTTP ≥ 500) | Sistema | `GET /metricas` (`servicio/api.py`) | En tiempo real | > 0 errores consecutivos (ej. modelo no exportado, HTTP 503) |
| Latencia p50 y p95 (`latencia_p95_ms`) | Sistema | Middleware HTTP (`servicio/api.py`) | En tiempo real | p95 > 100 ms por par (o lote semanal > 24 h) |
| Tasa de recomendación (`prob >= umbral`) | Modelo (indirecta) | `monitoreo/predicciones.jsonl` (`resumen_proxy`) | El mismo día del corte semanal | Caída o alza > 25 % respecto a la referencia de validación |
| Probabilidad media y cobertura de campos faltantes | Modelo (indirecta) | `monitoreo/predicciones.jsonl` | El mismo día del corte semanal | Desvío sostenido > 20 % o aumento de `afinidad_campo = "desconocido"` |
| Average Precision (AP) por semana y versión | Modelo (directa) | `monitoreo/desempeno.py` (cruce con curación) | Tras revisión humana (demora operativa estimada: 1–4 semanas) | Caída > 20 % frente a la referencia (en muestra funcional: AP 0,2731; en desarrollo completo se fija sobre 2017–2024) |
| Recall y precisión al umbral operativo | Modelo (directa) | `monitoreo/desempeno.py` (cruce con curación) | Tras revisión humana madura | Recall < 75 % de la línea base o alza sostenida de falsas alertas |

## Notas sobre latencia de etiquetas y límites

- **Demora de la verdad (`ground truth`):** los vínculos publicación–financiamiento solo se confirman cuando curación revisa la lista semanal o aparecen acknowledgments/registros externos; durante esa ventana, las métricas indirectas (`resumen_proxy` y deriva de entradas) sirven como señal temprana, pero no confirman por sí solas si el modelo degradó o si cambió la composición de publicaciones.
- **Ceguera de las métricas de sistema:** `GET /salud` y `GET /metricas` pueden reportar latencias estables y 0 errores HTTP mientras el modelo pierde poder de ordenamiento (por ejemplo, si cambia el esquema de nombres de campos académicos o aparecen nuevos programas de financiamiento).

## Deriva

Con [`monitoreo/simular_deriva.py`](../monitoreo/simular_deriva.py) se construyó la referencia sobre entrenamiento (cortes `[2.0, 4.0, 8.0]` para `antiguedad` y categorías `igual`, `distinto`, `desconocido` para `afinidad_campo`, guardada en `monitoreo/referencia_deriva.json`) y se evaluaron 200 ventanas de 300 pares de la muestra funcional (`SHA-256: 721dbdb4d4b4`):

| Escenario (200 ventanas de 300 pares) | PSI `antiguedad` | PSI `afinidad_campo` | AP media |
|---|---:|---:|---:|
| Ventanas normales (media) | 0,1626 | 0,0101 | 0,2830 |
| Ventanas normales (percentil 95 / máximo) | 0,3552 / 0,5276 | 0,0305 / 0,0428 | 0,3731 / 0,4923 |
| Deriva de datos (peso ×6 en `antiguedad <= 2` o campo conocido) | 0,6388 | 0,2076 | 0,3808 |
| Deriva conceptual (vínculos reales desplazados a `antiguedad > 8`) | 0,1626 | 0,0101 | 0,0454 |

- **Umbral elegido (`0,45` en `MonitorDeDeriva`):** en la muestra funcional de 400 publicaciones (80 en validación interna), la varianza grupal entre particiones produce PSI de `antiguedad` con media 0,1626; por eso un umbral de `0,15` dispara `50,0 %` de falsas alarmas. Con `0,45`, las falsas alarmas bajan a `1,0 %` (`0,010`) conservando `92,0 %` (`0,920`) de detección de deriva de datos. Al migrar al desarrollo completo (2017–2024), este umbral debe recalibrarse sobre ventanas reales de producción.
- **Integración en el servicio:** `servicio/api.py` registra cada par evaluado en `MonitorDeDeriva` y expone `GET /deriva` con `pares_en_ventana`, `psi` y `alerta`.
- **Qué deriva NO detecta esta alerta:** no detecta **deriva conceptual** (cuando `P(X)` no cambia pero sí cambia qué pares son vínculos verdaderos, desplomando la AP a `0,0454` con PSI idéntico al normal), ni deriva en variables no monitoreadas por `MonitorDeDeriva` como `authors_count` o metadatos textuales externos.

