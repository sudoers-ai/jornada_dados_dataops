-- cenario_s1: clientes recorrentes (3+ pedidos) acumulados ao fim de cada dia.
-- Corrija AQUI e rode: make conferir c=s1
with por_cliente as (
    select id_cliente, count(*) as n_pedidos
    from {{ ref('stg_pedidos') }}
    group by id_cliente
),
dias as (
    select distinct dia from {{ ref('stg_pedidos') }}
)
select
    d.dia,
    (select count(*) from por_cliente where n_pedidos >= 3) as n_recorrentes
from dias d
order by d.dia
