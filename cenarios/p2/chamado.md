# O painel zerou os cancelamentos

**De:** Paulo, da Logística

> Uso o `cenario_p2` para acompanhar, por dia, quantos pedidos foram **entregues**
> e quantos foram **cancelados**. Desde ontem a coluna de cancelados está zerada
> em todos os dias — e eu sei que teve cancelamento. Os entregues parecem certos.
> Ficou parecendo que ninguém cancela nada.

**Está resolvido quando:** há uma linha por dia (os 31 dias de agosto), com o
número de pedidos **entregues** e **cancelados** certo em cada dia.

## Como resolver

1. Olhe o resultado: `make conferir c=p2` (ele diz onde não bate).
2. Corrija `dbt_project/models/marts/cenario_p2.sql` e salve.
3. Confira: `make conferir c=p2`

Não mexa na origem (schema `loja`): o problema está no modelo.
