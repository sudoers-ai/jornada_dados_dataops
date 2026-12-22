# 9️⃣ O incidente e o runbook

> ⬅️ [README principal](../../README.md) · Etapa 9 de 9

| | |
|---|---|
| **Você constrói** | o runbook e a recuperação |
| **Tempo** | 30 minutos |

## 🎯 Por que esta etapa existe

Agora o treino de verdade: um incidente. A gold some, o painel fica vazio, e
você tem que voltar ao normal **com calma e com método** — seguindo um
**runbook**. A IA ajuda a achar a causa a partir do log, mas **a sugestão é
conferida**: a IA não decide sozinha.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [DBRE com PostgreSQL | Aula 40 – Observabilidade na prática: acessos anormais de madrugada no JBoss](https://www.youtube.com/watch?v=dyolaeOgOP8)
<!-- videos:fim -->

## ✍️ Sua vez

1. Escreva o runbook (copie o modelo e complete):

   ```bash
   cp docs/runbook.exemplo.md docs/runbook.md
   ```

   Ele deve ter: sintoma, diagnóstico (incluindo **a sugestão da IA e como você
   a conferiu**), como recuperar e a revisão sem culpados.

2. Provoque o incidente e recupere seguindo o seu runbook:

   ```bash
   make incidente                 # a gold some
   make status                    # veja o estrago
   make dag d=2026-08-30          # recupere a carga (passo do runbook)
   ```

## ✔️ Confira a etapa 9

```bash
make conferir e=9
```

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=9` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

A conferência vê se o runbook existe, se registra a sugestão da IA conferida, e
se o serviço voltou (a gold existe de novo).

## ✅ Antes de seguir

* [ ] Escrevi `docs/runbook.md` com a sugestão da IA conferida
* [ ] Provoquei o incidente e recuperei seguindo o runbook
* [ ] `make conferir e=9` termina com **Etapa 9 conferida**
* [ ] `make status` mostra a trilha completa

---

# 🏁 Trilha completa

Agora começam os **chamados do dia a dia**. Veja-os com `make cenarios` e abra
o primeiro: `make cenario c=j1`.
