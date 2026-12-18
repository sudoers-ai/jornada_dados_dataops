-- cenario_j3: pedidos ENTREGUES por estado (UF) em agosto.
-- Corrija AQUI e rode: make conferir c=j3
select
    c.uf,
    count(*) as n_entregues
from {{ ref('stg_pedidos') }} p
join {{ ref('stg_clientes') }} c on c.id = p.id_cliente
group by c.uf
