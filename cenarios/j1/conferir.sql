with ref as (
    select id_produto, sum(quantidade * preco_unitario)::numeric(14,2) as receita
    from loja.itens group by id_produto
),
aluno as (select id_produto, receita_total from prod.cenario_j1),
n as (
    select (select count(*) from aluno)                                   as linhas,
           (select count(*) from ref)                                     as esperado,
           (select count(*) from aluno a join ref r using (id_produto)
              where a.receita_total is distinct from r.receita)           as diferentes
)
select v.ok, v.texto
from n, lateral (values
    (1, linhas = esperado,
        case when linhas = esperado then format('um produto por linha (%s produtos)', esperado)
             else format('%s linhas, e deveria ter %s (um por produto)', linhas, esperado) end),
    (2, diferentes = 0,
        case when diferentes = 0 then 'a receita de cada produto bate com a origem'
             else format('%s produto(s) com a receita errada', diferentes) end)
) v(i, ok, texto)
order by v.i
