# 🧰 Os comandos (e o que cada um faz por baixo)

> ⬅️ [README principal](../README.md)

Nada aqui é mágica: cada `make` é um atalho para comandos `docker`.

| Comando | O que faz |
|---|---|
| `make verificar` | confere Docker, portas e memória (só lê) |
| `make subir` | `docker compose up -d` e, na primeira vez, carrega a origem |
| `make carregar` | recarrega a origem (schema `loja`); as suas views e tabelas ficam |
| `make status` | os serviços e o resumo de cada etapa |
| `make conferir e=N` | confere a etapa N (0 a 9), item por item |
| `make conferir c=j1` | confere um chamado do dia a dia |
| `make dag d=2026-08-30` | roda a carga noturna para um dia |
| `make backfill de=... ate=...` | refaz um período |
| `make incidente` | simula um incidente (a gold some) |
| `make psql` | abre o psql no banco `liga` |
| `make sql f=arquivo.sql` | roda um `.sql` no banco `liga` |
| `make cenario c=j1` / `make dica c=j1` / `make cenarios` | os chamados do dia a dia |
| `make derruba` | para os containers (mantém os dados) |
| `make limpar` | para tudo e apaga o banco |
| `make logs s=airflow` | segue os logs de um serviço |
| `make diagnostico` | junta tudo que o instrutor precisa |

Manutenção: `make testar-trilha`, `make testar-cenarios` e `make testar-voltar`.
