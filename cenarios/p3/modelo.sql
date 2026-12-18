-- cenario_p3: receita diária e média móvel de 7 dias (dia atual + 6 anteriores).
-- Corrija AQUI e rode: make conferir c=p3
with diario as (
    select p.dia, sum(i.valor)::numeric(14,2) as receita
    from {{ ref('stg_pedidos') }} p
    join {{ ref('stg_itens') }} i on i.id_pedido = p.id
    group by p.dia
)
select
    dia,
    receita,
    avg(receita) over (
        order by dia
        rows between 7 preceding and 1 preceding
    )::numeric(14,2) as media_7d
from diario
