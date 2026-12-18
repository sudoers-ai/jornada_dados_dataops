# A carga falhou, e ninguém foi avisado

**De:** Rafa, do time de Compras

> Oi! O time novo me pediu um **ranking de produtos por receita** e eu
> adicionei o modelo `cenario_j1` na carga. Só que hoje de manhã o painel não
> atualizou — e, pior, **ninguém ficou sabendo** que a carga tinha falhado de
> madrugada. Consegue fazer a carga voltar a rodar verde, e garantir que, se
> falhar de novo, a gente seja avisado?

**Está resolvido quando:** o modelo `cenario_j1` constrói sem erro (a carga
volta a passar) e traz uma linha por produto, com a receita certa — e você
confirma que o alerta `CargaNoturnaFalhou` está ativo.

## Como resolver

1. Rode a carga e veja o erro: `make dag d=2026-08-30` (a tarefa `dbt_marts` falha).
2. Abra o seu modelo `dbt_project/models/marts/cenario_j1.sql` e corrija.
3. Confira: `make conferir c=j1`

Não mexa na origem (schema `loja`): o problema está no modelo.
