-- cenario_p1: receita e nº de pedidos por categoria (painel da Controladoria).
-- Corrija AQUI e rode: make conferir c=p1
select
    pr.categoria,
    sum(i.valor)::numeric(14,2)   as receita,
    count(distinct i.id_pedido)   as pedidos
from {{ ref('stg_itens') }} i
group by pr.categoria
