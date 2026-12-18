-- cenario_j1: ranking de produtos por receita (pedido do time de Compras).
-- Corrija AQUI e rode: make conferir c=j1
select
    p.id            as id_produto,
    p.nome,
    sum(i.valor_total)::numeric(14,2) as receita_total
from {{ ref('stg_itens') }} i
join {{ ref('stg_produtos') }} p on p.id = i.id_produto
group by p.id, p.nome
