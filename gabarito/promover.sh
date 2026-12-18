#!/usr/bin/env bash
# Promove a carga de um ambiente para o seguinte - SO se os testes passarem.
# O "portao": o dbt build roda os modelos E os testes; se um teste falha, o
# build sai com erro e a mudanca nao e promovida.
#
#   bash ci/promover.sh dev        valida em desenvolvimento
#   bash ci/promover.sh homolog    valida em homologacao
#   bash ci/promover.sh prod       publica em producao
set -euo pipefail
AMBIENTE="${1:-homolog}"
cd "$(dirname "$0")/../dbt_project"
echo "==> construindo e testando em: $AMBIENTE"
AMBIENTE="$AMBIENTE" /opt/dbt-venv/bin/dbt build --profiles-dir . --target "$AMBIENTE"
echo "==> $AMBIENTE verde: a mudanca passou no portao e pode ser promovida"
