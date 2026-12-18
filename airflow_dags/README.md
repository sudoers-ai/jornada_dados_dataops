# As DAGs do Airflow

> ⬅️ [README principal](../README.md)

Aqui ficam os fluxos que o Airflow orquestra. A pasta inteira é montada em
`/opt/airflow/dags` dentro do container.

## `carga_noturna`

A carga da madrugada da Liga, da origem até a gold do painel:

```
aguardar_fonte -> dbt_staging -> dbt_marts -> dbt_test -> checar_frescor -> fim
```

- **Agendada** para as 6h (`0 6 * * *`), antes das 8h.
- **Retentativas** com espera crescente (`retries=2`, `retry_exponential_backoff`):
  uma falha passageira se resolve sozinha.
- **`dbt_marts`** recebe o dia da execução (`{{ ds }}`); é o que faz o
  **backfill** de 30 dias bater com a carga diária.

Para rodar um dia, sem precisar do agendador (determinístico):

```bash
make dag d=2026-08-30        # roda a carga noturna para 30/08
make backfill de=2026-08-01 ate=2026-08-30
```
