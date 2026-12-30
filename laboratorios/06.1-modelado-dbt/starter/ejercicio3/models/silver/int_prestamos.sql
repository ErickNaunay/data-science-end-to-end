-- Listo: los prestamos ya estan limpios. Grano: una fila por prestamo.
select prestamo_id, socio_id, libro_id, fecha_prestamo, dias, dias_atraso, multa_usd
from {{ source('raw', 'prestamos') }}
