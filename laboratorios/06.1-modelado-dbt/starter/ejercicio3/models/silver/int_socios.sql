select socio_id, ciudad, tipo from {{ source('raw', 'socios') }}
