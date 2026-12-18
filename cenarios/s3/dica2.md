**Dica 2: o que está errado.** `criado_em between '2026-08-10' and '2026-08-12'`
compara uma **data-hora** com a meia-noite de cada data. `'2026-08-12'` vira
`2026-08-12 00:00:00`, então todo pedido do dia 12 feito depois da meia-noite fica
de fora. É o erro clássico de borda em reprocessamento por período.
