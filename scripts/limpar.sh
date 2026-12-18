#!/usr/bin/env bash
# make limpar - para tudo e APAGA os dados (recomeca do zero). So os volumes
# DESTE projeto. Pede confirmacao (ou SIM=1 para pular).
set -uo pipefail
cd "$(dirname "$0")/.."
R="\033[91m"; V="\033[92m"; F="\033[0m"

if [ "${SIM:-}" != 1 ]; then
  echo -e "  ${R}Isto vai parar os containers e APAGAR o banco deste laboratório.${F}"
  read -r -p "  Tem certeza? digite 'sim': " resposta
  [ "$resposta" = sim ] || { echo "  cancelado."; exit 0; }
fi

docker compose down -v
echo -e "  ${V}✅ Laboratório limpo.${F} Para recomeçar: make subir"
