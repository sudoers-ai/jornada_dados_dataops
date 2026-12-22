# 5️⃣ Agendamento e retentativas

> ⬅️ [README principal](../../README.md) · Etapa 5 de 9

| | |
|---|---|
| **Você constrói** | a política de retentativas da carga |
| **Tempo** | 20 minutos |

## 🎯 Por que esta etapa existe

A rede piscou, o banco demorou meio segundo — e a carga caiu, às 3h, e acordou
alguém. A **falha passageira não pode acordar ninguém**: a tarefa tenta de
novo, esperando um pouco mais a cada vez (*exponential backoff*). A carga é
agendada para as **6h** (`0 6 * * *`), antes das 8h.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Aula 20 - Introdução ao Airflow](https://www.youtube.com/watch?v=teOaGidr4a8)
<!-- videos:fim -->

## ✍️ Sua vez

Sem configuração, a carga **não** tenta de novo (`retries = 0`): uma falha
passageira derruba tudo. Escreva a sua política:

```bash
cp config/retentativas.exemplo.json config/retentativas.json
```

Ajuste `config/retentativas.json` (é seu, fica fora do Git) para **tentar de
novo pelo menos 2 vezes**, com **espera crescente**:

```json
{ "retries": 2, "espera_segundos": 30, "espera_crescente": true }
```

A DAG lê esse arquivo nos `default_args`.

As retentativas valem para a carga **agendada**. O `make dag` e o
`make backfill` são a carga na mão: cada tarefa roda uma vez só, para você ver
o erro na hora.

## ✔️ Confira a etapa 5

```bash
make conferir e=5
```

## ✅ Antes de seguir

* [ ] Entendi por que a falha passageira não deve acordar ninguém
* [ ] Escrevi `config/retentativas.json` com `retries >= 2` e espera crescente
* [ ] `make conferir e=5` termina com **Etapa 5 conferida**

---

# ➡️ Continue em [trilha/06_backfill/README.md](../06_backfill/README.md) — Backfill de 31 dias
