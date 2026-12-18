**Dica 2: o que está errado.** O modelo soma `i.valor_total`, mas essa coluna
não existe em `stg_itens`. O valor de cada item já vem calculado na coluna
`valor` (quantidade × preço). É por isso que a carga quebra na madrugada.