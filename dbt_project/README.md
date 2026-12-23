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

Para rodar à mão, monte o comando. O que você precisa saber:

* o dbt mora no container do Airflow, num ambiente próprio: o executável está em `/opt/dbt-venv/bin/`.
  Entre no container com `docker compose exec airflow bash` e vá para a pasta `dbt_project/`;
* há um subcomando que roda os modelos **e** os testes de uma vez: `/opt/dbt-venv/bin/dbt --help`
  lista todos;
* cada ambiente é um *target* do `profiles.yml` dessa pasta. Sem dizer qual, vale o da variável
  `AMBIENTE` (`prod`, se você não mudou).
