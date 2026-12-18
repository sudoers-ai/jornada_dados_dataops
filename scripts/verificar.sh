#!/usr/bin/env bash
# make verificar - confere Docker, portas e memoria ANTES de subir. So LE.
set -uo pipefail
cd "$(dirname "$0")/.." && . scripts/comum.sh
problemas=0

echo
echo -e "  ${N}Verificando o seu ambiente${F}"
echo

if docker info >/dev/null 2>&1; then
  echo -e "  ${V}✅${F} Docker respondendo"
else
  echo -e "  ${R}❌${F} Docker não está respondendo (ele está aberto?)"; problemas=$((problemas+1))
fi

if docker compose version >/dev/null 2>&1; then
  echo -e "  ${V}✅${F} Docker Compose v2"
else
  echo -e "  ${R}❌${F} Falta o Docker Compose v2"; problemas=$((problemas+1))
fi

for p in "${PORTA_AIRFLOW:-9640}" "${PORTA_POSTGRES:-9641}" "${PORTA_PROMETHEUS:-9642}" "${PORTA_GRAFANA:-9643}" "${PORTA_STATSD:-9644}"; do
  if command -v ss >/dev/null 2>&1 && ss -ltn 2>/dev/null | grep -q ":$p "; then
    echo -e "  ${A}⚠️${F}  a porta $p está ocupada (troque no .env se não subir)"
  else
    echo -e "  ${V}✅${F} porta $p livre"
  fi
done

mem=$(free -g 2>/dev/null | awk '/^Mem:/{print $7}')
if [ -n "${mem:-}" ]; then
  if [ "$mem" -ge 4 ]; then
    echo -e "  ${V}✅${F} memória livre: ${mem} GB"
  else
    echo -e "  ${A}⚠️${F}  só ${mem} GB livres. O laboratório (Airflow + Postgres + Grafana) pede uns 4 GB."
  fi
fi

echo
if [ "$problemas" = 0 ]; then
  echo -e "  ${V}Tudo certo.${F} Suba com: make subir"
else
  echo -e "  ${R}$problemas problema(s).${F} Veja docs/windows.md e docs/faq.md"
fi
echo
exit 0
