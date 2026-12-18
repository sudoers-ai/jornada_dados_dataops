-- cenario_p2: pedidos entregues e cancelados por dia.
-- Corrija AQUI e rode: make conferir c=p2
select
    p.dia,
    count(*)                                        as n_entregues,
    count(*) filter (where p.status = 'cancelado')  as n_cancelados
from {{ ref('stg_pedidos') }} p
where p.status = 'entregue'
group by p.dia
