#!/usr/bin/env bash
# Copie para ci/promover.sh e complete. A ideia: construir e TESTAR num
# ambiente; so promover se os testes passarem.
set -euo pipefail
AMBIENTE="${1:-homolog}"
cd "$(dirname "$0")/../dbt_project"

# TODO: rode o dbt build no ambiente (ele roda os modelos E os testes).
#       Dica: /opt/dbt-venv/bin/dbt build --profiles-dir . --target "$AMBIENTE"
echo "TODO: construir e testar em $AMBIENTE"
