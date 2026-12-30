-- Grano: una fila por cliente.
-- TODO 3: hay clientes con una ciudad anterior. Deja solo la vigente.
select cliente_id, ciudad
from {{ source('raw', 'clientes') }}
