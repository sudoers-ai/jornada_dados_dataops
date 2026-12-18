#!/usr/bin/env bash
# make conferir e=N - "fiz certo?": confere UMA etapa, item por item.
set -uo pipefail
cd "$(dirname "$0")/.." && . scripts/comum.sh

e="${1:-}"
case "$e" in
  [0-9]) ;;
  *)
    echo "uso: make conferir e=N   (N é a etapa, de 0 a 9)"
    echo "     0 ambiente | 1 git e revisão | 2 testes de dados | 3 CI/CD | 4 a DAG"
    echo "     5 retentativas | 6 backfill | 7 observabilidade | 8 frescor e SLO | 9 o incidente"
    echo "     Para conferir um chamado: make conferir c=j1"
    exit 1 ;;
esac

exigir_no_ar || exit 1

estados=""
for s in $SERVICOS; do estados="$estados${estados:+,}$s=$(saude "$s")"; done

no_airflow python -m liga.trilha conferir "$e" "$estados"
