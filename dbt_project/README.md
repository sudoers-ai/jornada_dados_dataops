# O projeto dbt

> ⬅️ [README principal](../README.md)

Transforma a origem (`loja`) nas tabelas que o painel lê, em camadas:

- **staging** (views): `stg_clientes`, `stg_produtos`, `stg_pedidos`, `stg_itens` —
  limpam e tipam a origem.
- **marts** (tabelas): `dim_cliente` e `fct_pedidos_dia` (a gold: um dia por linha).

Os **testes de dados** genéricos ficam nos `schema.yml` (`not_null`, `unique`,
`relationships`, `accepted_values`). Os **testes singulares** (os que valem para o
negócio) você escreve na etapa 2, em `tests/`.

Três ambientes, um por schema do mesmo Postgres (`dev`, `homolog`, `prod`), escolhidos
pela variável `AMBIENTE` — é assim que a etapa de CI/CD promove a mudança.

Rodar à mão (dentro do container do Airflow):

```bash
docker compose exec airflow bash -c 'cd dbt_project && /opt/dbt-venv/bin/dbt build --profiles-dir .'
```
