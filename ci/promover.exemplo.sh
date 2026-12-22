#!/usr/bin/env bash
# Copie para ci/promover.sh e complete. A ideia: construir e TESTAR num
# ambiente; so promover se os testes passarem.
set -euo pipefail
AMBIENTE="${1:-homolog}"
cd "$(dirname "$0")/../dbt_project"

# TODO: rode o dbt build no ambiente (ele roda os modelos E os testes).
#       Dica: o executavel do dbt fica em /opt/dbt-venv/bin/. Cada ambiente e um
#       target do profiles.yml (em dbt_project/, a pasta em que este script ja
#       esta): descubra como dizer ao dbt que o alvo e o $AMBIENTE.
echo "TODO: construir e testar em $AMBIENTE"
