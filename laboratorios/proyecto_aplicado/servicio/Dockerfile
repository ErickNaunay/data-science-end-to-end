FROM python:3.11-slim
WORKDIR /app
COPY servicio/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY modelado/pipeline_proyecto.py modelado/datos_proyecto.py ./modelado/
COPY monitoreo/deriva.py monitoreo/referencia_deriva.json ./monitoreo/
COPY servicio/api.py servicio/modelo.joblib servicio/modelo_version.txt ./servicio/
EXPOSE 8000
CMD ["uvicorn", "servicio.api:app", "--host", "0.0.0.0", "--port", "8000"]
