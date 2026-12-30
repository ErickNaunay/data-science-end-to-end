-- Una pregunta de negocio con el star schema: monto por ciudad y categoria.
-- Se corre con: python3 consultar.py
select c.ciudad, p.categoria, count(*) as ventas, round(sum(f.monto_neto), 2) as monto
from fct_ventas f
join dim_cliente c on f.cliente_id = c.cliente_id
join dim_producto p on f.producto_id = p.producto_id
group by c.ciudad, p.categoria
order by monto desc
