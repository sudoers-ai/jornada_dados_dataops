with ref as (
    select pr.categoria,
           sum(i.quantidade * i.preco_unitario)::numeric(14,2) as receita,
           count(distinct i.id_pedido)                         as pedidos
    from loja.itens i
    join loja.produtos pr on pr.id = i.id_produto
    group by pr.categoria
),
aluno as (select categoria, receita, pedidos from prod.cenario_p1),
n as (
    select (select count(*) from aluno)                                   as linhas,
           (select count(*) from ref)                                     as esperado,
           (select count(*) from aluno a join ref r using (categoria)
              where a.receita is distinct from r.receita)                 as rec_dif,
           (select count(*) from aluno a join ref r using (categoria)
              where a.pedidos is distinct from r.pedidos)                 as ped_dif
)
select v.ok, v.texto
from n, lateral (values
    (1, linhas = esperado,
        case when linhas = esperado then format('uma linha por categoria (%s categorias)', esperado)
             else format('%s linhas, e deveriam ser %s (uma por categoria)', linhas, esperado) end),
    (2, rec_dif = 0,
        case when rec_dif = 0 then 'a receita por categoria bate com a origem'
             else format('%s categoria(s) com a receita errada', rec_dif) end),
    (3, ped_dif = 0,
        case when ped_dif = 0 then 'o número de pedidos por categoria bate'
             else format('%s categoria(s) contando itens no lugar de pedidos', ped_dif) end)
) v(i, ok, texto)
order by v.i
