# Ejercicio 1: imagen de entrenar.py.
# Ya construye. Construyela y correla antes de tocar nada.

FROM python:3.11-slim
WORKDIR /app

# TODO 2: lightgbm necesita libgomp1, una libreria del sistema operativo que
# pip no instala. Agregala con apt-get.

# TODO 1: cambia una linea de entrenar.py y vuelve a construir: pip install
# corre otra vez. Reordena estas lineas para que un cambio en el codigo no
# repita la instalacion.
COPY . .
RUN pip install --no-cache-dir -r requirements.txt

# TODO 3: la imagen no dice que correr. El comando por defecto es
# python entrenar.py
