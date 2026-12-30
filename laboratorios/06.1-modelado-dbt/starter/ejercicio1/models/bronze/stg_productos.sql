select id as producto_id, nombre as producto, categoria
from {{ source('raw', 'productos') }}
