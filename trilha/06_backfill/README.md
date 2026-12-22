# 6️⃣ Backfill: refazer 31 dias

> ⬅️ [README principal](../../README.md) · Etapa 6 de 9

| | |
|---|---|
| **Você constrói** | os 31 dias refeitos, iguais à carga diária |
| **Tempo** | 20 minutos |

## 🎯 Por que esta etapa existe

Descobriram que a carga ficou errada por três dias. Ou um modelo mudou e é
preciso **reprocessar o passado**. O *backfill* refaz um período — e o
resultado tem que ser **igual ao da carga diária**. É isso que a gold
incremental por dia garante: cada dia é refeito isolado.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Aula 20 - Introdução ao Airflow](https://www.youtube.com/watch?v=teOaGidr4a8)
<!-- videos:fim -->

## ✍️ Sua vez

Refaça agosto inteiro:

```bash
make backfill de=2026-08-01 ate=2026-08-31
```

Ao fim, a gold tem os 31 dias e o total de pedidos **bate com a origem**.

## ✔️ Confira a etapa 6

```bash
make conferir e=6
```

A conferência compara o total da gold com a contagem direta na origem (se o
backfill estiver certo, os dois números são iguais) e vê se a carga terminou
verde em cada um dos 31 dias: uma carga só já cria a gold inteira, mas não
prova que você refez o período.

## ✅ Antes de seguir

* [ ] Rodei o backfill de agosto inteiro
* [ ] A gold tem os 31 dias e o total bate com a origem
* [ ] `make conferir e=6` termina com **Etapa 6 conferida**

---

# ➡️ Continue em [trilha/07_observabilidade/README.md](../07_observabilidade/README.md) — Logs, métricas e alertas
