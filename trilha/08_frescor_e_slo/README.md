# 8️⃣ Frescor e SLO

> ⬅️ [README principal](../../README.md) · Etapa 8 de 9

| | |
|---|---|
| **Você constrói** | a meta de frescor com o negócio |
| **Tempo** | 20 minutos |

## 🎯 Por que esta etapa existe

"O painel tem que estar pronto até as 8h, com todos os dias de agosto." Isso é
um **SLO**: uma meta de frescor acordada com o negócio. A carga grava o frescor
(`ops.frescor`: quando a gold foi atualizada e quantas linhas tem), e uma
consulta de SLO diz se a meta foi cumprida — e a **violação aparece** quando
não foi.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [DBRE com PostgreSQL | Aula 39 – Data Observability: métricas, linhagem e ferramentas](https://www.youtube.com/watch?v=tRf2_bHggu8)
<!-- videos:fim -->

## ✍️ Sua vez

Escreva a consulta de SLO. Copie o modelo e complete:

```bash
cp ops/slo.exemplo.sql ops/slo.sql
```

Ela deve devolver a última atualização, quantos dias a gold tem e se está
**dentro do SLO** ou em **violação**. Rode:

```bash
make sql f=ops/slo.sql
```

## ✔️ Confira a etapa 8

```bash
make conferir e=8
```

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=8` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## ✅ Antes de seguir

* [ ] A carga gravou o frescor da gold em `ops.frescor`
* [ ] Escrevi `ops/slo.sql`, que mostra se o SLO foi cumprido
* [ ] `make conferir e=8` termina com **Etapa 8 conferida**

---

# ➡️ Continue em [trilha/09_o_incidente/README.md](../09_o_incidente/README.md) — O incidente e o runbook
