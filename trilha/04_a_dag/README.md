# 4️⃣ A DAG: a ordem da carga noturna

> ⬅️ [README principal](../../README.md) · Etapa 4 de 9

| | |
|---|---|
| **Você constrói** | a carga noturna rodando de ponta a ponta |
| **Tempo** | 30 minutos |

## 🎯 Por que esta etapa existe

A carga tem uma ordem: a origem chega, depois o staging, depois os marts,
depois os testes, e só então o frescor. Uma DAG (um grafo de dependências)
garante que nenhum passo rode antes da hora. A carga da Liga é a
`carga_noturna` (veja `airflow_dags/carga_noturna.py`):

```
aguardar_fonte → dbt_staging → dbt_marts → dbt_test → checar_frescor → fim
```

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Aula 20 - Introdução ao Airflow](https://www.youtube.com/watch?v=teOaGidr4a8)
- [Aula 16 - Airflow](https://www.youtube.com/watch?v=PjfHY-EWuZs)
- [Ferramentas para Pipelines - Airflow, Nifi e Streamsets](https://www.youtube.com/watch?v=qBBiMEYIW4k)
<!-- videos:fim -->

## ✍️ Sua vez

Abra o Airflow em **http://localhost:9640** (usuário `sudoers`, senha
`password`) e veja a `carga_noturna`. Depois rode a carga de um dia — sem
depender do agendador, de forma determinística:

```bash
make dag d=2026-08-30
```

Ela cria a gold `prod.fct_pedidos_dia`, com uma linha por dia de agosto.

## ✔️ Confira a etapa 4

```bash
make conferir e=4
```

## ✅ Antes de seguir

* [ ] Abri o Airflow e vi a DAG `carga_noturna` com a ordem das tarefas
* [ ] Rodei `make dag d=2026-08-30` e a carga terminou verde
* [ ] A gold `prod.fct_pedidos_dia` tem os 31 dias de agosto
* [ ] `make conferir e=4` termina com **Etapa 4 conferida**

---

# ➡️ Continue em [trilha/05_agendamento_e_retries/README.md](../05_agendamento_e_retries/README.md) — Agendamento e retentativas
