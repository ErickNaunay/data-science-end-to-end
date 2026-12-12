# Despliegue semanal de GrantMatch

Cada semana, el equipo de curación recibe una lista de financiamientos candidatos por publicación para revisar y confirmar vínculos. Proponemos tener la lista lista en 24 horas desde el cierre semanal; es un objetivo de servicio del laboratorio. Los candidatos se conocen al cerrar la ingesta. La muestra funcional contiene 7.700 pares de 400 publicaciones y su tamaño no estima el volumen semanal real.

El lote lee los campos publicados del trabajo y del financiamiento, sus años y el número de autores. Calcula la afinidad temática y los años transcurridos desde el inicio. Solo debe usar metadatos disponibles en el corte. Si falta la fecha del financiamiento, aplica la imputación aprendida. La etiqueta se usa después para evaluar la lista.

El lote permite revisar cobertura, conteos y versión antes de publicar un ranking reproducible. Una petición en línea podría incorporar una publicación posterior al corte, pero necesitaría recuperar todos sus candidatos para ordenar el top tres. Un incidente en el servicio afectaría directamente a la consulta del usuario. Con el lote, una publicación nueva espera al siguiente corte.
