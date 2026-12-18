-- O SLO de frescor da carga noturna: a gold do painel tem que estar
-- atualizada e cobrir os 30 dias de agosto. A violacao aparece aqui.
SELECT
    (SELECT max(atualizado_em) FROM ops.frescor)        AS ultima_atualizacao,
    (SELECT count(*) FROM prod.fct_pedidos_dia)          AS dias_na_gold,
    CASE
        WHEN (SELECT count(*) FROM prod.fct_pedidos_dia) >= 30
        THEN 'dentro do SLO'
        ELSE 'VIOLACAO DE SLO: faltam dias na gold'
    END AS situacao;
