# GrantMatch en los laboratorios

Esta carpeta ocupa el lugar de `psets/proyecto/` en los ejercicios 3. Cada fila combina una publicación y un financiamiento candidato. La prueba funcional usa la muestra del PSet 3, con negativos al azar. Los notebooks imprimen fuente y huella. La evaluación final de 2025 queda reservada.

## Cómo correr el servicio

Desde la raíz del curso, activa el entorno con las versiones de `requirements.txt`. Define `GRANTMATCH_ROOT` con la ruta de tu clon de GrantMatch, inicia el servidor MLflow del curso y configura `MLFLOW_TRACKING_URI=http://127.0.0.1:5050`. Ejecuta los notebooks de `modelado/` en orden según su sesión. Al disponer de `pset_3/data/processed/pares_train.parquet` y su manifiesto, el lector valida la huella y usa el desarrollo completo. El test de 2025 se conserva para evaluación final.

Desde esta carpeta:

```sh
python -m servicio.exportar
docker build -f servicio/Dockerfile -t grantmatch-laboratorio .
docker run --rm -p 127.0.0.1:18080:8000 grantmatch-laboratorio
```

También puedes ejecutar `uvicorn servicio.api:app --port 18080`. Una petición `POST /predecir` recibe metadatos como estos:

```json
{"publication_year":2024,"award_start_year":2020,"authors_count":3,"work_field_name":"Salud","award_field_name":"Salud"}
```

En la prueba del contenedor de 12-02, el bosque limitado devolvió `{"probabilidad_vinculo":0.4829477454769918}`. Una estimación ordena candidatos para revisión humana. Las pruebas se ejecutan desde la raíz del curso con `python -m pytest laboratorios/proyecto_aplicado -v`.
