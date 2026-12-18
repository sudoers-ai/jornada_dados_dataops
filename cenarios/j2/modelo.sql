-- cenario_j2: ticket médio por estado (UF). Receita ÷ número de pedidos.
-- Corrija AQUI e rode: make conferir c=j2
select
    c.uf,
    sum(i.valor)::numeric(14,2)                   as receita,
    count(*)                                      as pedidos,
    (sum(i.valor) / count(*))::numeric(14,2)      as ticket_medio
from {{ ref('stg_pedidos') }} p
join {{ ref('stg_clientes') }} c on c.id = p.id_cliente
join {{ ref('stg_itens') }} i on i.id_pedido = p.id
group by c.uf
