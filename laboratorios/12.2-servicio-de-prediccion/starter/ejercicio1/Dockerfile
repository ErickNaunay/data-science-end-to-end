# Antes de construir corre python entrenar.py, para que exista modelo_tarifa.joblib.
#
#     docker build -t servicio-tarifa .
#     docker run --rm -p 8000:8000 servicio-tarifa
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY preparacion_taxis.py features_taxis.py servicio.py modelo_tarifa.joblib ./
EXPOSE 8000
# TODO 5: por defecto uvicorn escucha solo dentro del contenedor. Agrega
# "--host", "0.0.0.0" para que reciba peticiones de afuera.
CMD ["uvicorn", "servicio:app", "--port", "8000"]
