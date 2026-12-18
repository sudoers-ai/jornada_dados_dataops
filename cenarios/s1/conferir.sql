with ordenado as (
    select id_cliente,
           criado_em::date as dia,
           row_number() over (partition by id_cliente order by criado_em::date, id) as rn
    from loja.pedidos
),
terceiro as (
    select id_cliente, dia as dia_recorrente
    from ordenado
    where rn = 3
),
dias as (select distinct criado_em::date as dia from loja.pedidos),
ref as (
    select d.dia,
           (select count(*) from terceiro t where t.dia_recorrente <= d.dia) as n_recorrentes
    from dias d
),
aluno as (select dia, n_recorrentes from prod.cenario_s1),
n as (
    select (select count(*) from aluno)                                   as linhas,
           (select count(*) from aluno a join ref r using (dia)
              where a.n_recorrentes is distinct from r.n_recorrentes)     as dif,
           (select count(*) from aluno a1 join aluno a2
              on a2.dia = a1.dia + 1
              where a2.n_recorrentes < a1.n_recorrentes)                  as caiu
)
select v.ok, v.texto
from n, lateral (values
    (1, linhas = 30,
        case when linhas = 30 then 'uma linha por dia (30 dias)'
             else format('%s linhas, e deveriam ser 30', linhas) end),
    (2, caiu = 0,
        case when caiu = 0 then 'o número de recorrentes nunca cai de um dia para o outro'
             else format('%s dia(s) em que o número de recorrentes diminuiu (está fixo no total do mês?)', caiu) end),
    (3, dif = 0,
        case when dif = 0 then 'os recorrentes acumulados por dia batem'
             else format('%s dia(s) com o número de recorrentes errado', dif) end)
) v(i, ok, texto)
order by v.i
