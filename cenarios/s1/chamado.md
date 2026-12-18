# "Quantos clientes já eram recorrentes a cada dia?"

**De:** Clara, de CRM

> Quero acompanhar, dia a dia de agosto, quantos clientes já tinham virado
> **recorrentes** — ou seja, já tinham feito o 3º pedido até aquele dia. O
> `cenario_s1` me dá um número, mas ele é o **mesmo em todos os dias**: parece o
> total do mês inteiro repetido. Eu queria ver a curva subindo ao longo do mês.

**Está resolvido quando:** há uma linha por dia (os 30 dias), e `n_recorrentes`
conta os clientes que já tinham 3 pedidos ou mais **até aquele dia** — um número
que não diminui de um dia para o outro e termina no total do mês.

## Como resolver

1. Olhe o resultado: `make conferir c=s1` (o número vem igual em todo dia).
2. Corrija `dbt_project/models/marts/cenario_s1.sql` e salve.
3. Confira: `make conferir c=s1`

Não mexa na origem (schema `loja`): é um problema de "ponto no tempo" no modelo.
