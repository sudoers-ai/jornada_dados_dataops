-- Teste de dados: a gold tem que ter os 30 dias de agosto. Se faltar um dia,
-- este SELECT devolve o buraco e o teste falha.
with dias as (
    select generate_series('2026-08-01'::date, '2026-08-30'::date, interval '1 day')::date as dia
)
select d.dia
from dias d
left join {{ ref('fct_pedidos_dia') }} g on g.dia = d.dia
where g.dia is null
