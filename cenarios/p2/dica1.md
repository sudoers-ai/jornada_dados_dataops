**Dica 1: onde olhar.** Compare, para um dia, o que o seu modelo devolve em
`n_cancelados` com a origem:
`select count(*) from loja.pedidos where status='cancelado' and criado_em::date='2026-08-10';`
Na origem tem cancelados; no seu modelo, a coluna está zerada.
