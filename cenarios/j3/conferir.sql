with ref as (
    select c.uf, count(*) as n_entregues
    from loja.pedidos p
    join loja.clientes c on c.id = p.id_cliente
    where p.status = 'entregue'
    group by c.uf
),
aluno as (select uf, n_entregues from prod.cenario_j3),
n as (
    select (select count(*) from aluno)                                   as linhas,
           (select coalesce(sum(n_entregues),0) from aluno)               as total_aluno,
           (select coalesce(sum(n_entregues),0) from ref)                 as total_ref,
           (select count(*) from aluno a join ref r using (uf)
              where a.n_entregues is distinct from r.n_entregues)         as diferentes
)
select v.ok, v.texto
from n, lateral (values
    (1, linhas = 3,
        case when linhas = 3 then 'uma linha por estado (SP, MG, RJ)'
             else format('%s linhas, e deveriam ser 3', linhas) end),
    (2, total_aluno = total_ref,
        case when total_aluno = total_ref then format('o total de entregues bate (%s)', total_ref)
             else format('você contou %s, e o total de entregues ainda não bate com o da origem', total_aluno) end),
    (3, diferentes = 0,
        case when diferentes = 0 then 'a contagem por UF está certa'
             else format('%s UF(s) com a contagem errada', diferentes) end)
) v(i, ok, texto)
order by v.i
