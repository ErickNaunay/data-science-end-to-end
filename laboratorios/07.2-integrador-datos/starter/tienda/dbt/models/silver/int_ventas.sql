-- Grano: una fila por venta.
-- TODO 2: hay ventas enviadas dos veces, con otro envio_id. Deja una por
-- venta_id.
select venta_id, cliente_id, producto, fecha, unidades, round(unidades * precio_usd, 2) as monto_usd
from {{ ref('stg_ventas') }}
