-- Grano: una fila por linea de pedido pagado. Solo claves y medidas.
select
    pedido_id || '-' || linea as venta_id,
    pedido_id, linea, cliente_id, producto_id, fecha, cantidad, monto_neto
from {{ ref('int_ventas') }}
