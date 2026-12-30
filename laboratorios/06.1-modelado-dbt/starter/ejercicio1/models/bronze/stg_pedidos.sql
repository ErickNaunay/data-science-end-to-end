-- TODO 1: Bronze solo ordena nombres y tipos. Lee la tabla con
-- source('raw', 'pedidos') en lugar de raw.pedidos, asi dbt sabe de donde
-- viene.
select id as pedido_id, CustID as cliente_id, cast(fecha_txt as timestamp) as fecha,
       estado, cast(updated_at as timestamp) as actualizado
from raw.pedidos
