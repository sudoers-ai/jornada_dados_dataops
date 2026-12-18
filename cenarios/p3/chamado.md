# A média móvel da receita não bate

**De:** Bianca, de Dados & BI

> No `cenario_p3` eu mostro, por dia, a **receita** e a **média móvel de 7 dias**
> (o dia e os 6 anteriores) — é com ela que a gente projeta a demanda. Só que a
> média não casa com a conta que faço na mão: parece deslocada um dia, como se
> estivesse sempre olhando para trás demais.

**Está resolvido quando:** há uma linha por dia (os 31 dias), com a receita do dia
e a média móvel de 7 dias (dia atual mais os 6 anteriores) certas.

## Como resolver

1. Olhe o resultado: `make conferir c=p3`.
2. Corrija `dbt_project/models/marts/cenario_p3.sql` e salve.
3. Confira: `make conferir c=p3`

Não mexa na origem (schema `loja`): o problema está na janela da função.
