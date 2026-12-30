-- Grano: una fila por dia.
select distinct fecha, extract(year from fecha) as anio, extract(month from fecha) as mes, dayname(fecha) as dia_semana
from {{ ref('int_ventas') }}
