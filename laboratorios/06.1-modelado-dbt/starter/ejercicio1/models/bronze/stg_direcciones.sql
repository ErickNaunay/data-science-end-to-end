select id as direccion_id, cust_id as cliente_id, ciudad, principal = 'si' as es_principal
from {{ source('raw', 'direcciones') }}
