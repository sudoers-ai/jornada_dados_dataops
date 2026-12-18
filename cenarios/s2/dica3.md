**Dica 3: como resolver.** Use o `range` por tempo:
`count(*) over (order by p.criado_em range between interval '24 hours' preceding and current row)`.
Ele conta todos os pedidos de `criado_em - 24h` até o pedido atual. Salve e rode
`make conferir c=s2`.
