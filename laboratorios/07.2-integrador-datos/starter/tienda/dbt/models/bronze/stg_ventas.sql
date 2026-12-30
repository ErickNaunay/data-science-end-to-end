select envio_id, venta_id, cliente_id, producto, unidades, precio_usd, cast(fecha as date) as fecha
from {{ source('raw', 'ventas') }}
