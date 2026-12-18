-- cenario_s3: reprocessamento do período 2026-08-10 a 2026-08-12 (refazer só esses dias).
-- Corrija AQUI e rode: make conferir c=s3
select
    p.criado_em::date               as dia,
    sum(i.valor)::numeric(14,2)     as receita,
    count(distinct p.id)            as n_pedidos
from {{ ref('stg_pedidos') }} p
join {{ ref('stg_itens') }} i on i.id_pedido = p.id
where p.criado_em between '2026-08-10' and '2026-08-12'
group by p.criado_em::date
