-- Grano: una fila por cliente.
-- TODO 4: algunos clientes tienen dos direcciones y el join los repite. Une
-- solo con la direccion principal.
-- El conteo de direcciones se agrega antes de unir: una fila por cliente en
-- cada lado del join.
with conteo as (
    select cliente_id, count(*) as numero_direcciones
    from {{ ref('stg_direcciones') }}
    group by cliente_id
)
select c.cliente_id, c.nombre, c.segmento, d.ciudad, n.numero_direcciones
from {{ ref('stg_clientes') }} c
left join conteo n on c.cliente_id = n.cliente_id
left join {{ ref('stg_direcciones') }} d on c.cliente_id = d.cliente_id
