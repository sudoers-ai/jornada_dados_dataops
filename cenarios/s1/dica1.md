**Dica 1: onde olhar.** O seu modelo conta, uma vez só, os clientes com 3+
pedidos no mês inteiro, e repete esse total em todo dia. Repare: `por_cliente`
não olha a data. Um cliente só vira recorrente **no dia do seu 3º pedido** — e
antes disso ele não deveria contar.
