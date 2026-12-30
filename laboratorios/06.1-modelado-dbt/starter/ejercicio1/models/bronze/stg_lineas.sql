select pedido as pedido_id, n as linea, prod as producto_id, cant as cantidad,
       precio as precio_usd, desc_pct as descuento_pct
from {{ source('raw', 'lineas') }}
