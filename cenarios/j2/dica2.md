**Dica 2: o que está errado.** O modelo junta `stg_pedidos` com `stg_itens`:
cada pedido com 3 itens vira 3 linhas. O `count(*)` conta **itens**, não
pedidos — e o ticket médio (receita ÷ itens) fica pequeno demais.