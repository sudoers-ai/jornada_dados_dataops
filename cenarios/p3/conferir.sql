with diario as (
    select p.criado_em::date as dia,
           sum(i.quantidade * i.preco_unitario)::numeric(14,2) as receita
    from loja.pedidos p
    join loja.itens i on i.id_pedido = p.id
    group by p.criado_em::date
),
ref as (
    select dia, receita,
           avg(receita) over (
               order by dia
               rows between 6 preceding and current row
           )::numeric(14,2) as media_7d
    from diario
),
aluno as (select dia, receita, media_7d from prod.cenario_p3),
n as (
    select (select count(*) from aluno)                                   as linhas,
           (select count(*) from aluno a join ref r using (dia)
              where a.receita is distinct from r.receita)                 as rec_dif,
           (select count(*) from aluno a join ref r using (dia)
              where a.media_7d is distinct from r.media_7d)               as mm_dif
)
select v.ok, v.texto
from n, lateral (values
    (1, linhas = 31,
        case when linhas = 31 then 'uma linha por dia (31 dias)'
             else format('%s linhas, e deveriam ser 31', linhas) end),
    (2, rec_dif = 0,
        case when rec_dif = 0 then 'a receita diária bate'
             else format('%s dia(s) com a receita errada', rec_dif) end),
    (3, mm_dif = 0,
        case when mm_dif = 0 then 'a média móvel de 7 dias bate'
             else format('%s dia(s) com a média móvel errada (confira a janela)', mm_dif) end)
) v(i, ok, texto)
order by v.i
