# 1️⃣ Git e revisão: nada entra sem revisão

> ⬅️ [README principal](../../README.md) · Etapa 1 de 9

| | |
|---|---|
| **Você constrói** | a sua revisão da carga, num ramo próprio |
| **Tempo** | 20 minutos |

## 🎯 Por que esta etapa existe

Às 8h o painel está vazio e ninguém sabe o que aconteceu. A primeira defesa
contra isso não é ferramenta nenhuma: é **ninguém mexer na carga sozinho e
direto no main**. Toda mudança vai num ramo, passa por uma revisão (a sua, com
método, ou a de um colega) e só então entra.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Aula 02 -  Git New Game](https://www.youtube.com/watch?v=FGNX5V7Ug-8)
- [Aula 02  - Usando o repositório Git](https://www.youtube.com/watch?v=wpVAiUiqTFQ)
- [A importância do versionamento de dados](https://www.youtube.com/shorts/kWVAAT_fgEs) — corte rápido
<!-- videos:fim -->

## ✍️ Sua vez

1. Crie um ramo de trabalho (não fique no `main`):

   ```bash
   git switch -c aula/carga-noturna
   ```

2. Copie o modelo da revisão e **preencha-o** — marque cada item com `[x]`
   só depois de olhar de verdade:

   ```bash
   cp revisao/revisao.exemplo.md revisao/revisao.md
   ```

   O arquivo `revisao/revisao.md` é **seu** (fica fora do Git). É a sua resposta.

## ✔️ Confira a etapa 1

```bash
make conferir e=1
```

A conferência passa quando você está num ramo de trabalho e a revisão está
preenchida, sem nenhum item em aberto.

> 🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=1` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## ✅ Antes de seguir

* [ ] Estou num ramo de trabalho, não no main (`git branch` mostra `aula/carga-noturna`)
* [ ] Preenchi `revisao/revisao.md` e entendi cada item que marquei
* [ ] `make conferir e=1` termina com **Etapa 1 conferida**

---

# ➡️ Continue em [trilha/02_testes_de_dados/README.md](../02_testes_de_dados/README.md) — Testes de dados
