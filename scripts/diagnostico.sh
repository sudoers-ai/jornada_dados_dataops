#!/usr/bin/env bash
# make diagnostico - junta tudo que o instrutor precisa para te ajudar. So LE.
set -uo pipefail
cd "$(dirname "$0")/.." && . scripts/comum.sh
echo "== docker compose ps =="
docker compose ps 2>&1 || true
echo; echo "== estado dos serviços =="
for s in $SERVICOS; do echo "$s: $(saude "$s")"; done
echo; echo "== últimas linhas do Airflow =="
docker logs --tail 40 dataops_airflow 2>&1 || true
echo; echo "== DAGs com erro de import =="
no_airflow airflow dags list-import-errors 2>&1 || true
