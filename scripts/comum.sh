#!/usr/bin/env bash
# Cores e funcoes usadas pelo status.sh, conferir.sh e cenario.sh.
# Tudo aqui so LE o ambiente: nenhum container e criado, parado ou alterado.
V="\033[92m"; A="\033[93m"; R="\033[91m"; C="\033[90m"; N="\033[1m"; F="\033[0m"

[ -f .env ] && set -a && . ./.env && set +a
PORTA_AIRFLOW="${PORTA_AIRFLOW:-9640}"

# os servicos e os containers deles
SERVICOS="postgres airflow statsd prometheus grafana"
container() { echo "dataops_$1"; }

saude() {
  local e
  e=$(docker inspect -f '{{if .State.Health}}{{if eq .State.Status "running"}}{{.State.Health.Status}}{{else}}{{.State.Status}}{{end}}{{else}}{{.State.Status}}{{end}}' "$(container "$1")" 2>/dev/null | tr -d '[:space:]')
  echo "${e:-ausente}"
}

# o motor roda dentro do container do Airflow (tem psql, dbt e as libs Python)
no_airflow() { docker compose exec -T airflow "$@"; }

exigir_no_ar() {
  local s criados=0 fora=""
  if ! docker info >/dev/null 2>&1; then
    echo; echo -e "  ${R}❌${F} O Docker não está respondendo. Ele está aberto? (make verificar)"; echo; return 1
  fi
  for s in postgres airflow; do
    [ "$(saude "$s")" != ausente ] && criados=$((criados + 1))
  done
  if [ "$criados" = 0 ]; then
    echo; echo -e "  ${R}❌${F} Nenhum serviço no ar. Suba com ${N}make subir${F} e confira de novo."; echo; return 1
  fi
  for s in postgres airflow; do
    case "$(saude "$s")" in healthy|starting|running) ;; *) fora="$fora $s" ;; esac
  done
  if [ -n "$fora" ]; then
    echo; echo -e "  ${R}❌${F} Fora do ar:$fora. Rode ${N}make subir${F} (e veja: make status)"; echo; return 1
  fi
  # container criado por uma versao antiga, como root: o que ele grava voce nao salva
  if [ "$(docker inspect -f '{{.Config.User}}' "$(container airflow)" 2>/dev/null)" = root ]; then
    echo; echo -e "  ${R}❌${F} O curso mudou. Rode ${N}make subir${F} e tente de novo."; echo; return 1
  fi
  bash scripts/esperar.sh || return 1
}
