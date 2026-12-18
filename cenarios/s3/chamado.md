# "Refaça só os três dias que vieram errados"

**De:** Mariana, da Plataforma de Dados

> Deu problema na carga de **10 a 12 de agosto** e pediram para refazer **só** esses
> três dias. Montei o `cenario_s3` com a receita e o número de pedidos por dia no
> período, mas o total não bate com a carga diária: o dia **12** some, e a soma fica
> curta. O 10 e o 11 parecem ok. É como se o último dia do período escorregasse.

**Está resolvido quando:** há uma linha por dia do período (10, 11 e 12 de agosto),
com a receita e o número de pedidos certos em cada dia — iguais ao que a carga
diária produz.

## Como resolver

1. Olhe o resultado: `make conferir c=s3` (o dia 12 não aparece).
2. Corrija `dbt_project/models/marts/cenario_s3.sql` e salve.
3. Confira: `make conferir c=s3`

Não mexa na origem (schema `loja`): o problema é o recorte do período no modelo.
