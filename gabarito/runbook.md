# Runbook: a carga noturna falhou e o painel está vazio

> O passo a passo para voltar ao normal, com calma, mesmo às 8h com todo mundo perguntando.
> (Mandamento 6: paz na mente.)

## Sintoma
- O painel não atualizou; a gold `prod.fct_pedidos_dia` está vazia ou faltando dias.

## Diagnóstico
1. `make status` e o Airflow (http://localhost:9640): qual tarefa ficou vermelha?
2. `make logs s=airflow` e o log da tarefa: a mensagem de erro.
3. **Sugestão da IA:** peça ao assistente uma causa provável a partir do log.
   A IA costuma apontar certo, mas **a sugestão foi conferida** no log antes de agir:
   ela não decide sozinha.

## Recuperar
1. Corrija a causa (um modelo quebrado, uma coluna que mudou na origem).
2. Rode a carga do dia de novo: `make dag d=2026-08-30`.
3. Se faltam vários dias, refaça o período: `make backfill de=2026-08-01 ate=2026-08-31`.
4. Confirme o frescor e o SLO: `make conferir e=8`.

## Depois (revisão sem culpados)
- O que falhou, por que não foi visto antes, e qual alerta/teste evita a repetição.
- Sem procurar culpado: procurar a causa e a barreira que faltou.
