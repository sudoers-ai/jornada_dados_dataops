{{ config(materialized='incremental', unique_key='dia', incremental_strategy='delete+insert') }}

-- O fato que o painel e a diretoria leem: um pedido por dia vira uma linha.
-- Incremental por dia: quando a carga roda com a variavel "dia", refaz so
-- aquele dia (e e por isso que o backfill da etapa 6 bate com a carga diaria).
with pedidos as (
    select id, status, dia
    from {{ ref('stg_pedidos') }}
    {% if is_incremental() and var('dia', none) is not none %}
    where dia = '{{ var("dia") }}'
    {% endif %}
),
receita_pedido as (
    select id_pedido, sum(valor)::numeric(14,2) as receita
    from {{ ref('stg_itens') }}
    group by id_pedido
)
select
    p.dia,
    count(*)                                   as n_pedidos,
    count(*) filter (where p.status = 'entregue')   as n_entregues,
    count(*) filter (where p.status = 'cancelado')  as n_cancelados,
    coalesce(sum(r.receita), 0)::numeric(14,2) as receita
from pedidos p
left join receita_pedido r on r.id_pedido = p.id
group by p.dia
