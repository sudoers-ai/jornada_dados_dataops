with ref as (
    select p.criado_em::date as dia,
           sum(i.quantidade * i.preco_unitario)::numeric(14,2) as receita,
           count(distinct p.id)                                as n_pedidos
    from loja.pedidos p
    join loja.itens i on i.id_pedido = p.id
    where p.criado_em::date between '2026-08-10' and '2026-08-12'
    group by p.criado_em::date
),
aluno as (select dia, receita, n_pedidos from prod.cenario_s3),
n as (
    select (select count(*) from aluno)                                   as linhas,
           (select coalesce(sum(n_pedidos),0) from aluno)                 as tot_aluno,
           (select coalesce(sum(n_pedidos),0) from ref)                   as tot_ref,
           (select count(*) from aluno a join ref r using (dia)
              where a.receita is distinct from r.receita
                 or a.n_pedidos is distinct from r.n_pedidos)             as dif
)
select v.ok, v.texto
from n, lateral (values
    (1, linhas = 3,
        case when linhas = 3 then 'uma linha por dia do período (10, 11 e 12)'
             else format('%s linhas, e deveriam ser 3 (o dia 12 sumiu?)', linhas) end),
    (2, tot_aluno = tot_ref,
        case when tot_aluno = tot_ref then format('o total de pedidos do período bate (%s)', tot_ref)
             else format('você somou %s pedidos, e o período tem %s', tot_aluno, tot_ref) end),
    (3, dif = 0,
        case when dif = 0 then 'a receita e os pedidos de cada dia batem'
             else format('%s dia(s) com a receita ou os pedidos errados', dif) end)
) v(i, ok, texto)
order by v.i
