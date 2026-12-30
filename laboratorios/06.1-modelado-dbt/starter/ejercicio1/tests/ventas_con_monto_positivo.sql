-- Una prueba propia: falla si la consulta devuelve filas.
select venta_id, monto_neto
from {{ ref('fct_ventas') }}
where monto_neto <= 0
