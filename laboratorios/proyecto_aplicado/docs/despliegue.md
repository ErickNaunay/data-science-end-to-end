# Despliegue semanal de GrantMatch

Cada semana, el equipo de curación recibe una lista de financiamientos candidatos por publicación para revisar y confirmar vínculos. Proponemos tener la lista lista en 24 horas desde el cierre semanal; es un objetivo de servicio del laboratorio. Los candidatos se conocen al cerrar la ingesta. La muestra funcional contiene 7.700 pares de 400 publicaciones y su tamaño no estima el volumen semanal real.

El lote lee los campos publicados del trabajo y del financiamiento, sus años y el número de autores. Calcula la afinidad temática y los años transcurridos desde el inicio. Solo debe usar metadatos disponibles en el corte. Si falta la fecha del financiamiento, aplica la imputación aprendida. La etiqueta se usa después para evaluar la lista.

El lote permite revisar cobertura, conteos y versión antes de publicar un ranking reproducible. Una petición en línea podría incorporar una publicación posterior al corte, pero necesitaría recuperar todos sus candidatos para ordenar el top tres. Un incidente en el servicio afectaría directamente a la consulta del usuario. Con el lote, una publicación nueva espera al siguiente corte.

## Versionado y registro

En el registro local de MLflow del curso (separado del registro y alias `champion` del proyecto grupal GrantMatch), el modelo del laboratorio se registra bajo el nombre `grantmatch-laboratorios` mediante [`servicio/registrar_modelo.py`](../servicio/registrar_modelo.py), con su fuente de datos, huella SHA-256, hiperparámetros y `ap_val` en validación interna por publicación.

- **Versiones registradas localmente (muestra funcional, semilla 42):**
  - **Versión 1** (`min_samples_leaf=10`, corrida `25f3c88ef41b`, `ap_val=0.2731`): corresponde al modelo final elegido en la Semana 11 y mantiene actualmente el alias `produccion`.
  - **Versión 2** (`min_samples_leaf=20`, corrida `fd997455f86c`, `ap_val=0.2740`): se probó su promoción y posterior reversión para verificar el flujo sin sobrescribir artefactos.
- **Criterio de promoción:** una nueva versión solo pasa al alias `produccion` si mejora la Average Precision en validación interna agrupada por publicación (y, con datos completos 2017–2024, mantiene o reduce el costo operativo esperado sin violar las pruebas automatizadas). La decisión la valida el responsable técnico del pipeline junto con curación y queda trazada en el registro de MLflow (corrida, parámetros, métricas y alias).
- **Empaquetado sin acceso al servidor:** `python -m servicio.exportar` descarga el artefacto apuntado por `grantmatch-laboratorios@produccion` a `servicio/modelo.joblib` y guarda el número de versión en `servicio/modelo_version.txt`; ambos archivos se copian dentro de la imagen Docker para que `/salud` y `/predecir` informen `version_modelo` sin consultar MLflow en tiempo de ejecución.
- **Pasos de reversión (rollback):**
  1. Mover el alias local a la versión anterior verificada: `python -m servicio.promover 1`.
  2. Reexportar el modelo y su número de versión: `python -m servicio.exportar`.
  3. Reconstruir y reiniciar el contenedor (o el proceso de servicio) y comprobar `version_modelo` en `GET /salud`.

