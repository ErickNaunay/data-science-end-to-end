-- TODO 2: un pedido tiene una fila por cada cambio de estado. Quedate con la
-- mas reciente: row_number() por pedido_id, ordenado por actualizado.
select pedido_id, cliente_id, fecha, estado
from {{ ref('stg_pedidos') }}
