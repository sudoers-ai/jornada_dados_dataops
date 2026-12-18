# 7️⃣ Logs, métricas e alertas

> ⬅️ [README principal](../../README.md) · Etapa 7 de 9

| | |
|---|---|
| **Você constrói** | o painel da plataforma e o alerta |
| **Tempo** | 30 minutos |

## 🎯 Por que esta etapa existe

Voltando ao começo: às 8h o painel estava vazio e ninguém sabia. A
observabilidade resolve isso: o Airflow manda **métricas** para o Prometheus,
o Grafana mostra o **painel da plataforma**, e um **alerta** dispara quando uma
tarefa falha — antes das 8h, em vez de alguém descobrir no susto.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [DBRE com PostgreSQL | Aula 03 – Confiabilidade, monitoramento e observabilidade](https://www.youtube.com/watch?v=UJb3nFhQ34s)
- [DBRE com PostgreSQL | Aula 36 – Arquitetura de observabilidade e 3 pilares: logs, métricas e traces](https://www.youtube.com/watch?v=6j0YqUpngEA)
- [DBRE com PostgreSQL | Aula 38 – Zabbix x New Relic x Datadog x Prometheus: comparação e integração](https://www.youtube.com/watch?v=lCC64iXoq74)
<!-- videos:fim -->

## ✍️ Sua vez

1. Rode a carga para gerar métricas (se ainda não rodou):

   ```bash
   make dag d=2026-08-30
   ```

2. Abra o **Grafana** em http://localhost:9643 → painel *Carga noturna da Liga*.
3. Abra o **Prometheus** em http://localhost:9642 → *Alerts*: veja o alerta
   `CargaNoturnaFalhou` (em `observabilidade/alertas.yml`).

## ✔️ Confira a etapa 7

```bash
make conferir e=7
```

A conferência vê se o Prometheus carregou o alerta, se está coletando as
métricas do Airflow e se já há métricas da carga.

## ✅ Antes de seguir

* [ ] A carga gerou métricas e elas aparecem no Prometheus
* [ ] O painel do Grafana abre e mostra a carga noturna
* [ ] O alerta `CargaNoturnaFalhou` está carregado
* [ ] `make conferir e=7` termina com **Etapa 7 conferida**

---

# ➡️ Continue em [trilha/08_frescor_e_slo/README.md](../08_frescor_e_slo/README.md) — Frescor e SLO
