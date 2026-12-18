# 📖 Glossário

> ⬅️ [README principal](../README.md)

- **DAG** — o grafo de tarefas de uma carga, com a ordem e as dependências. A da Liga é a `carga_noturna`.
- **Airflow** — o orquestrador que roda as DAGs no horário certo, com retentativas.
- **dbt** — a ferramenta que transforma dados em SQL, em camadas (staging → marts), e roda testes de dados.
- **staging / marts** — a camada de limpeza (views) e a camada final (tabelas gold que o painel lê).
- **CI/CD** — integração e entrega contínuas: a cada mudança, um robô constrói e testa; só o verde é promovido.
- **dev / homolog / prod** — os três ambientes (schemas), do desenvolvimento à produção.
- **backfill** — reprocessar um período do passado, dia a dia.
- **idempotência** — rodar de novo dá o mesmo resultado (é o que faz o backfill bater com a carga diária).
- **observabilidade** — enxergar o que acontece: logs, métricas e alertas.
- **Prometheus / Grafana** — guarda as métricas e dispara alertas / mostra o painel.
- **SLO** — a meta de serviço acordada com o negócio (aqui: frescor da gold até as 8h).
- **frescor** — há quanto tempo a gold foi atualizada.
- **runbook** — o passo a passo para voltar ao normal durante um incidente.
