#!/usr/bin/env bash
# make status - "onde eu parei?": os servicos e o resumo de cada etapa.
set -uo pipefail
cd "$(dirname "$0")/.." && . scripts/comum.sh

if ! docker info >/dev/null 2>&1; then
  echo; echo -e "  ${R}❌${F} O Docker não está respondendo. Ele está aberto? (make verificar)"; echo; exit 1
fi

echo
prontos=0; criados=0; linha=""
for s in $SERVICOS; do
  case "$(saude "$s")" in
    healthy)       prontos=$((prontos+1)); criados=$((criados+1)); bola="${V}●${F}" ;;
    starting|running) criados=$((criados+1)); bola="${A}●${F}" ;;
    ausente)       bola="${C}○${F}" ;;
    *)             criados=$((criados+1)); bola="${R}●${F}" ;;
  esac
  linha="$linha${linha:+   }$bola $s"
done

if [ "$criados" = 0 ]; then
  echo -e "  ${N}serviços${F}  ${C}nenhum no ar${F}"
  echo; echo -e "  Suba o ambiente com ${N}make subir${F} (o seu progresso fica guardado)."; echo; exit 0
fi

echo -e "  ${N}serviços${F}  $prontos de 5 prontos"
echo -e "   $linha"
echo

if [ "$(saude postgres)" != healthy ] || [ "$(saude airflow)" != healthy ]; then
  echo -e "  ${A}O Postgres e o Airflow precisam estar prontos para mostrar as etapas.${F}"
  echo -e "  ${C}Airflow leva cerca de 1 a 2 minutos na primeira subida.${F}"; echo; exit 0
fi

no_airflow python -m liga.trilha status
