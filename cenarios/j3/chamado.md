# Quantos pedidos entregues vieram de SP? o número não bate

**De:** Paulo, da Logística

> Pedi um `cenario_j3` com os **pedidos entregues por estado** em agosto, para
> planejar a logística. Mas o número de SP ficou igual ao total de pedidos de
> SP, como se nenhum tivesse sido cancelado nem estivesse a caminho. Dá uma olhada?

**Está resolvido quando:** há uma linha por UF, com a contagem de pedidos de
status **entregue** certa em cada estado.

## Como resolver

1. Olhe o resultado: `make conferir c=j3`.
2. Corrija `dbt_project/models/marts/cenario_j3.sql` e salve.
3. Confira: `make conferir c=j3`

Não mexa na origem (schema `loja`): o problema está no modelo.
