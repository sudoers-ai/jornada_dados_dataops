**Dica 2: o que está errado.** O modelo tem um `where p.status = 'entregue'`
que filtra a tabela **inteira**. Depois dele, só sobram pedidos entregues — então
o `filter (where status = 'cancelado')` nunca acha nada, e os cancelados zeram.
