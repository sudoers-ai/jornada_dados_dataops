# O monitor de volume está contando errado

**De:** Mariana, da Plataforma de Dados

> O `cenario_s2` me diz, para cada pedido, **quantos pedidos entraram na janela de
> 24 horas** que termina nele (ele incluído) — é o que alimenta o alerta de pico de
> volume. Mas o número está grudado no dia do calendário: um pedido da 1h da manhã
> "enxerga" os de 23h do mesmo dia (que vieram depois) e ignora os da tarde
> anterior (que estão dentro das 24h de verdade). Preciso da janela deslizante.

**Está resolvido quando:** há uma linha por pedido, e `pedidos_24h` conta os
pedidos cujo `criado_em` caiu na janela de 24 horas encerrada no próprio pedido
(da `criado_em - 24h` até `criado_em`, ele incluído).

## Como resolver

1. Olhe o resultado: `make conferir c=s2`.
2. Corrija `dbt_project/models/marts/cenario_s2.sql` e salve.
3. Confira: `make conferir c=s2`

Não mexa na origem (schema `loja`): troque a janela por calendário por uma janela
deslizante de tempo.
