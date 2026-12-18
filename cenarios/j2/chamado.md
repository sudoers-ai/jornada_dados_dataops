# O ticket médio por estado está estranho

**De:** Eduardo, da Diretoria Comercial

> Montei o `cenario_j2` para ver o **ticket médio por estado** (receita
> dividida pelo número de pedidos). Mas os valores vieram baixos demais, tipo
> R$ 6 mil de ticket médio, e eu sei que é bem mais que isso. Em SP, MG e RJ deu
> tudo errado. O que aconteceu?

**Está resolvido quando:** há uma linha por UF (SP, MG, RJ), com o número de
pedidos e o ticket médio certos (receita ÷ número de pedidos).

## Como resolver

1. Olhe o resultado: `make conferir c=j2` (ele diz onde não bate).
2. Corrija `dbt_project/models/marts/cenario_j2.sql` e salve.
3. Confira: `make conferir c=j2`

Não mexa na origem (schema `loja`): o problema está no modelo.
