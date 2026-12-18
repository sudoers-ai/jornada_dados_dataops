with ref as (
    select p.id,
           count(*) over (
               order by p.criado_em
               range between interval '24 hours' preceding and current row
           ) as pedidos_24h
    from loja.pedidos p
),
aluno as (select id, pedidos_24h from prod.cenario_s2),
n as (
    select (select count(*) from aluno)                                   as linhas,
           (select count(*) from ref)                                     as esperado,
           (select count(*) from aluno a join ref r using (id)
              where a.pedidos_24h is distinct from r.pedidos_24h)         as dif
)
select v.ok, v.texto
from n, lateral (values
    (1, linhas = esperado,
        case when linhas = esperado then format('uma linha por pedido (%s pedidos)', esperado)
             else format('%s linhas, e deveriam ser %s (uma por pedido)', linhas, esperado) end),
    (2, dif = 0,
        case when dif = 0 then 'a contagem de 24h bate em todos os pedidos'
             else format('%s pedido(s) com a contagem errada (ainda por dia do calendário?)', dif) end),
    (3, (select max(pedidos_24h) from aluno) = (select max(pedidos_24h) from ref),
        case when (select max(pedidos_24h) from aluno) = (select max(pedidos_24h) from ref)
             then format('o pico de 24h bate (%s pedidos)', (select max(pedidos_24h) from ref))
             else format('o pico ficou em %s, e deveria ser %s', (select max(pedidos_24h) from aluno), (select max(pedidos_24h) from ref)) end)
) v(i, ok, texto)
order by v.i
