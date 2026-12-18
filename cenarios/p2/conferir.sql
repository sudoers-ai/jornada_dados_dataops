with ref as (
    select p.criado_em::date                                   as dia,
           count(*) filter (where p.status = 'entregue')       as n_entregues,
           count(*) filter (where p.status = 'cancelado')      as n_cancelados
    from loja.pedidos p
    group by p.criado_em::date
),
aluno as (select dia, n_entregues, n_cancelados from prod.cenario_p2),
n as (
    select (select count(*) from aluno)                                   as linhas,
           (select count(*) from aluno a join ref r using (dia)
              where a.n_entregues is distinct from r.n_entregues)         as ent_dif,
           (select count(*) from aluno a join ref r using (dia)
              where a.n_cancelados is distinct from r.n_cancelados)       as can_dif
)
select v.ok, v.texto
from n, lateral (values
    (1, linhas = 30,
        case when linhas = 30 then 'uma linha por dia (30 dias de agosto)'
             else format('%s linhas, e deveriam ser 30', linhas) end),
    (2, ent_dif = 0,
        case when ent_dif = 0 then 'o número de entregues por dia bate'
             else format('%s dia(s) com os entregues errados', ent_dif) end),
    (3, can_dif = 0,
        case when can_dif = 0 then 'o número de cancelados por dia bate'
             else format('%s dia(s) com os cancelados errados (a coluna está zerada?)', can_dif) end)
) v(i, ok, texto)
order by v.i
