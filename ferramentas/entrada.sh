#!/usr/bin/env bash
# Sobe o Airflow enxuto (scheduler + webserver, LocalExecutor). Sem Celery,
# sem Redis. A primeira subida prepara o banco de metadados e o usuario.
set -euo pipefail

echo "preparando o banco de metadados do Airflow..."
airflow db migrate >/dev/null 2>&1 || airflow db init

airflow users create \
  --username sudoers --password password \
  --firstname Liga --lastname Sudoers \
  --role Admin --email voce@example.com >/dev/null 2>&1 || true

# a conexao que o dbt e os roteiros usam (o proprio Postgres, banco liga)
airflow connections delete liga_postgres >/dev/null 2>&1 || true
airflow connections add liga_postgres \
  --conn-uri "postgresql://sudoers:password@postgres:5432/liga" >/dev/null 2>&1 || true

echo "subindo o scheduler em segundo plano..."
airflow scheduler >/opt/airflow/logs/scheduler.out 2>&1 &

echo "subindo o webserver (porta 8080)..."
exec airflow webserver
