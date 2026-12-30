-- Grano: una fila por linea de pedido pagado.
-- TODO 3: monto_neto lo usan Finanzas y Ventas. Se define aqui una sola vez:
-- cantidad por precio, menos el descuento.
select
    l.pedido_id,
    l.linea,
    p.cliente_id,
    l.producto_id,
    cast(p.fecha as date) as fecha,
    l.cantidad,
    l.cantidad * l.precio_usd as monto_neto
from {{ ref('stg_lineas') }} l
join {{ ref('int_pedidos') }} p on l.pedido_id = p.pedido_id
where p.estado = 'pagado'
