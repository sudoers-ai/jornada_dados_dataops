# 🌙 DataOps, CI/CD, Orquestração e Confiabilidade — Liga Sudoers
> 🗺️ **Na Jornada, este curso é «A carga que falhou calada».** Você constrói a carga noturna e tudo o que faz dormir tranquilo: testes, esteira, alertas, meta de frescor e um runbook para o incidente.
> Veja onde ele fica no [Mapa da Jornada](https://sudoers-ai.github.io/#/mapa/jornada_dados_dataops) e [como a Jornada funciona](https://sudoers-ai.github.io/#/como).

> Disciplina **DE 12** da Jornada de Dados. Um laboratório **autocontido**, 100% Docker:
> tudo roda na sua máquina, com os dados da Liga Sudoers.

São 8h. O painel está vazio e **ninguém sabe se a carga da madrugada falhou, atrasou
ou nem começou**. Nesta disciplina você constrói a carga noturna da Liga e, mais do que
isso, tudo o que faz você dormir tranquilo: revisão antes de entrar, testes que barram o
dado ruim, uma esteira que não deixa a mudança quebrada chegar à produção, uma DAG com a
ordem certa, retentativas, backfill, métricas, alertas, uma meta de frescor (SLO) e um
runbook para quando — não *se* — o incidente vier.

O laboratório é o e-commerce da Liga (SP, MG e RJ). A origem é o mês de **agosto de 2026**
do momento **v1-padrao-2026-09** da Liga — fixo, para a conferência ser a mesma em
qualquer máquina.

## 🧰 O que você vai usar

| Serviço | Para quê | Porta (127.0.0.1) |
|---|---|---|
| **Airflow** | o orquestrador: a carga noturna | 9640 |
| **PostgreSQL** | a origem (`loja`) e os ambientes do dbt (`dev`, `homolog`, `prod`) | 9641 |
| **Prometheus** | as métricas e os alertas | 9642 |
| **Grafana** | o painel da plataforma | 9643 |
| **statsd** | leva as métricas do Airflow ao Prometheus | 9644 |

O **dbt** roda dentro do container do Airflow (bronze/silver/gold em SQL).

## ✅ Antes de começar

- **Docker** e **Docker Compose v2**.
- **Windows:** siga primeiro o [guia do Windows com WSL2](docs/windows.md) e trabalhe no
  terminal do **Ubuntu**.
- Confira tudo com: `make verificar`.

Laboratório enxuto (LocalExecutor, sem Celery nem Redis). Pede uns **4 GB** de RAM
livres e cerca de **4 GB** de disco para as imagens da Liga (baixadas uma vez).

## Instalar

Você vai precisar do Docker aberto. Só isso.

1. `make instalar` — baixa as ferramentas prontas da Jornada (só na primeira
   vez; depois fica guardado no seu computador).
2. `make subir` — liga tudo e deixa o ambiente pronto com os dados da Liga.

Pronto. Comece pela primeira pasta da trilha.

Dica: se um dia aparecer "há versão nova", é porque a Jornada melhorou as
ferramentas. Enquanto você estiver no meio de um desafio, nada muda. Quando
quiser atualizar, feche os desafios abertos e rode `make atualizar`.

## 🚀 Subir

```bash
make verificar      # Docker, portas e memória
make instalar       # baixa as imagens da Liga (só na 1ª vez)
make subir          # sobe os serviços e carrega a origem (leva 1 a 2 min na 1ª vez)
make status         # onde eu parei?
```

- Airflow: http://localhost:9640 (usuário `sudoers`, senha `password`)
- Grafana: http://localhost:9643 · Prometheus: http://localhost:9642

## 🧭 A trilha (as 9 etapas que contam)

Cada etapa confere o **estado** do ambiente (os arquivos, o banco, as DAGs, as
métricas). Nenhuma passa só por subir o ambiente: cada `make conferir e=N` pede algo
que **você** fez. O detalhe item a item é o `make conferir e=N`; o resumo, o `make status`.

| Etapa | O que você constrói | Roteiro |
|---|---|---|
| 1 | Git e revisão: nada entra sem revisão | [trilha/01_git_e_revisao](trilha/01_git_e_revisao/README.md) |
| 2 | Testes de dados: barrar o defeito | [trilha/02_testes_de_dados](trilha/02_testes_de_dados/README.md) |
| 3 | CI/CD: promover sem quebrar | [trilha/03_ci_cd](trilha/03_ci_cd/README.md) |
| 4 | A DAG da carga noturna | [trilha/04_a_dag](trilha/04_a_dag/README.md) |
| 5 | Agendamento e retentativas | [trilha/05_agendamento_e_retries](trilha/05_agendamento_e_retries/README.md) |
| 6 | Backfill de 31 dias | [trilha/06_backfill](trilha/06_backfill/README.md) |
| 7 | Logs, métricas e alertas | [trilha/07_observabilidade](trilha/07_observabilidade/README.md) |
| 8 | Frescor e SLO | [trilha/08_frescor_e_slo](trilha/08_frescor_e_slo/README.md) |
| 9 | O incidente e o runbook | [trilha/09_o_incidente](trilha/09_o_incidente/README.md) |

Comece pela [etapa 1](trilha/01_git_e_revisao/README.md).

> 📺 Para abrir o assunto (opcional): [DataOps](https://www.youtube.com/watch?v=yTZyATYkNj8) · [Introdução ao Airflow](https://www.youtube.com/watch?v=teOaGidr4a8) · [Entendendo o dbt](https://www.youtube.com/watch?v=8FlTcSvS_gU)

## Recursos complementares

As aulas do canal [@TalkSudoers](https://www.youtube.com/@TalkSudoers) acompanham a Jornada em
vídeo. Cada etapa mostra as aulas da sua; aqui ficam os cortes de apoio e as aulas para aprofundar.

<!-- videos:inicio apoio -->
## 📚 Material de apoio

Cortes rápidos que ajudam no dia a dia.

**Confiabilidade, qualidade e versionamento**

- [Governança de Machine Learning importa!](https://www.youtube.com/shorts/tRqdzuiGugA)
- [A importância do versionamento de dados](https://www.youtube.com/shorts/kWVAAT_fgEs)
- [Qualidade de Dados  Negócio Define, Você Executa!](https://www.youtube.com/shorts/Hg0D4-jEIWA)
<!-- videos:fim apoio -->

## 🔎 Conferir e destravar

```bash
make conferir e=4      # confere a etapa 4, item por item
```

🧭 **Travou?** Não há gabarito para baixar: os tokens de conhecimento vêm do que você mesmo resolve. Leia o «Se deu errado» da etapa, rode `make conferir e=N` para ver o que falta e peça ajuda na **Recepção** da Liga (o grupo em que você entra pelo link que o Cogno te envia no privado ao entrar na Liga): cole essa saída e marque o Oráculo. Os colegas ajudam, e o Cogno responde com uma dica enigmática, nunca com a resposta pronta.

## 🚨 Os chamados do dia a dia

Terminou a trilha? Começam os chamados: alguém da Liga relata um problema, sem dizer a
causa.

```bash
make cenarios          # a lista
make cenario c=j1      # abre o primeiro (cria o problema e mostra o pedido)
make dica c=j1         # a próxima dica (são 3)
make conferir c=j1     # resolveu? sem estragar o resto?
make cenario c=0       # desfaz os abertos
```

Como são feitos: [cenarios/README.md](cenarios/README.md).

## 🗂️ Mapa do repositório

| Pasta | O que tem |
|---|---|
| [`trilha/`](trilha/) | o passo a passo, etapa por etapa |
| [`airflow_dags/`](airflow_dags/README.md) | a DAG `carga_noturna` |
| [`dbt_project/`](dbt_project/README.md) | os modelos (staging e marts) e os testes de dados |
| [`observabilidade/`](observabilidade/) | Prometheus, alertas, statsd e o painel do Grafana |
| [`carga/`](carga/) | a origem fixa (schema `loja`) |
| [`cenarios/`](cenarios/README.md) | os chamados do dia a dia |
| [`docs/`](docs/) | [Windows](docs/windows.md) · [checklist](docs/checklist.md) · [comandos](docs/comandos.md) · [FAQ](docs/faq.md) · [glossário](docs/glossario.md) |

## 🪙 A Liga

Você trabalha para a Liga Sudoers e ganha 🪙 tokens de conhecimento por hora. Os tokens são do
jogo (não valem dinheiro e não mudam a nota) e são contados no app da Jornada, não aqui.
Este repositório não sabe de tokens: ele só confere o seu trabalho.

## 🆘 Deu errado?

- `make status` e `make diagnostico` mostram o estado.
- `make logs s=airflow` segue os logs de um serviço.
- Veja o [FAQ](docs/faq.md). Para recomeçar do zero: `make limpar` e `make subir`.

<!-- videos:inicio aprofundar -->
## Para aprofundar

Aulas e artigos mais longos, para quem quer ir além da trilha.

**Transformar dado em informação**

- [Capítulo 05 — A Indústria da Transformação: Do Petróleo ao SQL](https://medium.com/@aquino.vale/cap%C3%ADtulo-05-a-ind%C3%BAstria-da-transforma%C3%A7%C3%A3o-do-petr%C3%B3leo-ao-sql-fce91374c7b0) — artigo
- [Transformando dados em informação](https://medium.com/@aquino.vale/transformando-dados-em-informa%C3%A7%C3%A3o-393c8cb8298d) — artigo
<!-- videos:fim aprofundar -->
