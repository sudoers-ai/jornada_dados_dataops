**Dica 2: o que está errado.** Falta o "ponto no tempo". Para cada cliente,
descubra em que dia caiu o 3º pedido (numere os pedidos dele por data com
`row_number() over (partition by id_cliente order by dia, id)` e pegue o `= 3`).
Esse é o dia em que ele entra na conta.
