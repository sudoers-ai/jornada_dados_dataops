with ref as (
    select c.uf,
           count(distinct p.id)                                           as pedidos,
           (sum(i.quantidade * i.preco_unitario) / count(distinct p.id))::numeric(14,2) as ticket
    from loja.pedidos p
    join loja.clientes c on c.id = p.id_cliente
    join loja.itens i on i.id_pedido = p.id
    group by c.uf
),
aluno as (select uf, pedidos, ticket_medio from prod.cenario_j2),
n as (
    select (select count(*) from aluno)                                   as linhas,
           (select count(*) from aluno a join ref r using (uf)
              where a.pedidos is distinct from r.pedidos)                 as ped_errado,
           (select count(*) from aluno a join ref r using (uf)
              where a.ticket_medio is distinct from r.ticket)             as tic_errado
)
select v.ok, v.texto
from n, lateral (values
    (1, linhas = 3,
        case when linhas = 3 then 'uma linha por estado (SP, MG, RJ)'
             else format('%s linhas, e deveriam ser 3 (uma por UF)', linhas) end),
    (2, ped_errado = 0,
        case when ped_errado = 0 then 'o número de pedidos por UF está certo'
             else format('%s UF(s) contando itens no lugar de pedidos', ped_errado) end),
    (3, tic_errado = 0,
        case when tic_errado = 0 then 'o ticket médio por UF bate'
             else format('%s UF(s) com o ticket médio errado', tic_errado) end)
) v(i, ok, texto)
order by v.i
