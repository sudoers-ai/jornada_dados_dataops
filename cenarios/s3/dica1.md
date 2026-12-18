**Dica 1: onde olhar.** Compare o que o modelo traz para o dia 12 com a origem:
`select count(*) from loja.pedidos where criado_em::date='2026-08-12';`
Tem pedidos no dia 12, mas eles não aparecem no seu resultado. O recorte do
período está deixando o último dia de fora.
