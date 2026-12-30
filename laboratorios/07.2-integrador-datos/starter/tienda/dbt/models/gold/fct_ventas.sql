-- Grano: una fila por venta.
select venta_id, cliente_id, producto, fecha, unidades, monto_usd
from {{ ref('int_ventas') }}
