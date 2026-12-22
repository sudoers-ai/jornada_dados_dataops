# 2️⃣ Testes de dados: barrar o defeito

> ⬅️ [README principal](../../README.md) · Etapa 2 de 9

| | |
|---|---|
| **Você constrói** | dois testes de dados para a carga |
| **Tempo** | 30 minutos |

## 🎯 Por que esta etapa existe

O Pai da Mentira não apaga o dado: ele o contamina. Um pedido com data no
futuro, um dia que sumiu da gold — e o painel mostra um número que mente. Os
**testes de dados** pegam isso antes de chegar à diretoria.

O dbt já traz testes genéricos nos modelos (`not_null`, `unique`,
`relationships`, `accepted_values` — veja `dbt_project/models/*/schema.yml`).
Nesta etapa você escreve os **testes singulares**, os que valem para o negócio
da Liga.

<!-- videos:inicio -->
## 🎬 Vídeos desta etapa

- [Aula 01 - Qualidade em Dados](https://www.youtube.com/watch?v=FdxxQfWHMeQ)
- [Aula 19 - Entendendo DBT](https://www.youtube.com/watch?v=8FlTcSvS_gU)
- [Aula 14 - DBT](https://www.youtube.com/watch?v=EOar4HHU7wM)
- [Qualidade de Dados  Negócio Define, Você Executa!](https://www.youtube.com/shorts/Hg0D4-jEIWA) — corte rápido
<!-- videos:fim -->

## ✍️ Sua vez

Escreva (pelo menos) dois testes em `dbt_project/tests/` — a pasta é sua,
fica fora do Git. Cada teste é um `SELECT` que **devolve as linhas ruins**: se
voltar alguma, o teste falha.

1. `sem_pedido_no_futuro.sql`: nenhum pedido pode ter data depois de 2026-08-31.
2. `frescor_gold.sql`: a gold `fct_pedidos_dia` tem que ter os 31 dias de agosto.

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=2` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## 🧪 Experimente errar (recomendado)

Insira um pedido no futuro e veja o teste pegá-lo:

Antes de inserir, rode a carga uma vez com a origem boa (`make dag d=2026-08-30`):
assim a gold nasce só com os dias de agosto.

```bash
make dag d=2026-08-30     # a carga boa, primeiro
make psql
insert into loja.pedidos values (999999, 1, 'entregue', '2027-01-01 10:00');
\q
make dag d=2026-08-30     # a tarefa dbt_test fica vermelha
delete from loja.pedidos where id = 999999;   # desfaça (make carregar também volta tudo)
```

A gold ficou com 32 dias? É que a primeira carga rodou com o pedido do futuro na
origem. Apague o pedido e depois o dia a mais, no `make psql`:
`delete from prod.fct_pedidos_dia where dia > '2026-08-31';`

## ✔️ Confira a etapa 2

```bash
make conferir e=2
```

## ✅ Antes de seguir

* [ ] Escrevi dois testes de dados em `dbt_project/tests/`
* [ ] Fiz o "experimente errar" e vi a tarefa `dbt_test` ficar vermelha
* [ ] Os meus testes passam na origem boa (`make conferir e=2`)

---

# ➡️ Continue em [trilha/03_ci_cd/README.md](../03_ci_cd/README.md) — CI/CD
