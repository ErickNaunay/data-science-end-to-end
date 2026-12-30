FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY cargar_ventas.py ventas.csv ./
CMD ["python", "cargar_ventas.py"]
