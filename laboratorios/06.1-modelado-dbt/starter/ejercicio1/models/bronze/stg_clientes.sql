select CustID as cliente_id, Nombre as nombre, TIPO as segmento
from {{ source('raw', 'clientes') }}
