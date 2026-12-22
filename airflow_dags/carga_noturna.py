# -*- coding: utf-8 -*-
"""
A carga noturna da Liga: da origem (schema loja) ate a gold que o painel le.

    aguardar_fonte  ->  dbt_staging  ->  dbt_marts  ->  dbt_test  ->  checar_frescor

- Agendada para as 6h (antes das 8h, quando o painel precisa estar pronto).
- Retentativas com espera crescente: uma falha passageira nao acorda ninguem.
- O dbt_marts recebe o dia da execucao (ds); por isso o backfill de 31 dias
  da o mesmo resultado da carga diaria.
"""
import datetime as dt
import json
import os
import sys

from airflow import DAG
from airflow.operators.bash import BashOperator
from airflow.operators.empty import EmptyOperator
from airflow.operators.python import PythonOperator

import functions

DBT = "/opt/dbt-venv/bin/dbt"
PROJETO = "/opt/dataops/dbt_project"

# As retentativas da etapa 5 vem de um arquivo que o aluno escreve. Sem ele,
# a carga nao tenta de novo (retries=0): uma falha passageira derruba tudo.
_cfg = {}
_cfg_path = "/opt/dataops/config/retentativas.json"
if os.path.exists(_cfg_path):
    with open(_cfg_path, encoding="utf-8") as _fh:
        _cfg = json.load(_fh)

# A carga na mao (make dag, make backfill) roda cada tarefa uma vez so: o
# "airflow dags test" desta versao do Airflow nao conta as tentativas e, com
# retries, repetiria a tarefa vermelha sem parar. A carga agendada tenta de novo.
_na_mao = sys.argv[1:3] == ["dags", "test"]

padrao = {
    "owner": "liga_sudoers",
    "retries": 0 if _na_mao else int(_cfg.get("retries", 0)),
    "retry_delay": dt.timedelta(seconds=int(_cfg.get("espera_segundos", 30))),
    "retry_exponential_backoff": bool(_cfg.get("espera_crescente", False)),
    "max_retry_delay": dt.timedelta(minutes=5),
}

with DAG(
    dag_id="carga_noturna",
    description="A carga noturna da Liga: origem -> staging -> marts -> testes -> frescor",
    default_args=padrao,
    schedule="0 6 * * *",
    start_date=dt.datetime(2026, 8, 1),
    end_date=dt.datetime(2026, 8, 31),
    catchup=False,
    max_active_runs=1,
    tags=["liga", "dataops", "carga"],
) as dag:

    aguardar_fonte = PythonOperator(
        task_id="aguardar_fonte",
        python_callable=functions.registrar_extracao,
    )

    dbt_staging = BashOperator(
        task_id="dbt_staging",
        bash_command="cd %s && %s run --select staging --profiles-dir %s" % (PROJETO, DBT, PROJETO),
    )

    dbt_marts = BashOperator(
        task_id="dbt_marts",
        bash_command=(
            "cd %s && %s run --select marts --profiles-dir %s "
            "--vars '{\"dia\": \"{{ ds }}\"}'" % (PROJETO, DBT, PROJETO)
        ),
    )

    dbt_test = BashOperator(
        task_id="dbt_test",
        bash_command="cd %s && %s test --profiles-dir %s" % (PROJETO, DBT, PROJETO),
    )

    checar_frescor = PythonOperator(
        task_id="checar_frescor",
        python_callable=functions.checar_frescor,
    )

    fim = EmptyOperator(task_id="fim")

    aguardar_fonte >> dbt_staging >> dbt_marts >> dbt_test >> checar_frescor >> fim
