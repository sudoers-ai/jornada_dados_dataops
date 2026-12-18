**Dica 3: como resolver.** Acrescente
`join {{ ref('stg_produtos') }} pr on pr.id = i.id_produto` e some `i.valor`
(quantidade × preço, já pronto em `stg_itens`). Conte pedidos distintos com
`count(distinct i.id_pedido)`, não itens. Salve e rode `make conferir c=p1`.
