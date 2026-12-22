# 3️⃣ CI/CD: promover sem quebrar

> ⬅️ [README principal](../../README.md) · Etapa 3 de 9

| | |
|---|---|
| **Você constrói** | a esteira e o script de promoção |
| **Tempo** | 30 minutos |

## 🎯 Por que esta etapa existe

A mudança ruim não pode chegar à produção. O jeito de garantir isso é ter um
**portão**: a cada mudança, um robô constrói e **testa** os modelos; só passa
quem fica verde. E a promoção vai de **desenvolvimento → homologação →
produção**, cada um num schema próprio do mesmo banco (`dev`, `homolog`, `prod`).

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Aula 21 - DataOps](https://www.youtube.com/watch?v=yTZyATYkNj8)
- [DBRE com PostgreSQL | Aula 64 – Banco de dados e CI/CD: versionar a estrutura](https://www.youtube.com/watch?v=BvWvrZrSaNQ)
<!-- videos:fim -->

## ✍️ Sua vez

1. O script de promoção. Copie e complete:

   ```bash
   cp ci/promover.exemplo.sh ci/promover.sh && chmod +x ci/promover.sh
   ```

   Ele deve rodar `dbt build` no ambiente escolhido — o `build` roda os
   modelos **e** os testes, então uma mudança que quebra um teste não promove.

2. A esteira (GitHub Actions). Copie e complete:

   ```bash
   cp .github/workflows/ci.exemplo.yml .github/workflows/ci.yml
   ```

Os dois arquivos são seus (ficam fora do Git). Teste a promoção (o dbt mora
dentro do container do Airflow, então o script roda lá):

```bash
docker compose exec -T airflow bash ci/promover.sh homolog
```

## ✔️ Confira a etapa 3

```bash
make conferir e=3
```

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=3` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## ✅ Antes de seguir

* [ ] Tenho `ci/promover.sh` com o portão de testes (`dbt build`)
* [ ] Tenho `.github/workflows/ci.yml` rodando o `dbt build` (direto ou chamando o `ci/promover.sh`)
* [ ] Entendi por que a mudança ruim não chega à produção
* [ ] `make conferir e=3` termina com **Etapa 3 conferida**

---

# ➡️ Continue em [trilha/04_a_dag/README.md](../04_a_dag/README.md) — A DAG da carga noturna
