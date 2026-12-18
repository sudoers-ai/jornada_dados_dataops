**Dica 3: como resolver.** Tire o `where` de cima do modelo e conte cada status
na sua coluna, com `filter`:
`count(*) filter (where p.status = 'entregue') as n_entregues` e
`count(*) filter (where p.status = 'cancelado') as n_cancelados`. Salve e rode
`make conferir c=p2`.
