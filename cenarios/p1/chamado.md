# O deploy de sexta quebrou a carga noturna

**De:** Rafaela, da Controladoria

> O Júlio entregou o painel de **receita por categoria** na sexta, antes de sair
> de férias, e jurou que testou. Mas a carga da madrugada falhou: a tarefa
> `dbt_marts` ficou vermelha e o modelo `cenario_p1` não construiu. Como ninguém
> mais mexeu, suspeito do deploy de sexta. Preciso do painel para o fechamento.

**Está resolvido quando:** o modelo `cenario_p1` constrói (a carga volta a passar)
e traz uma linha por categoria, com a receita e o número de pedidos certos.

## Como resolver

1. Rode a carga e veja o erro: `make dag d=2026-08-30` (a tarefa `dbt_marts` falha).
2. Abra `dbt_project/models/marts/cenario_p1.sql` e descubra por que ele não constrói.
3. Confira: `make conferir c=p1`

Não mexa na origem (schema `loja`): o problema está no modelo. Um teste de dados
na CI (etapa 2) teria barrado esse deploy antes de chegar à produção.
