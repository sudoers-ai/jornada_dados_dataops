#!/usr/bin/env bash
# Chamado pelo make subir. O Airflow grava no repositorio: ele roda como o dono
# da pasta (voce), e nao como root, senao voce nao consegue salvar o modelo de um
# chamado. Aqui o dono vai para o .env (DONO_UID, lido pelo docker compose) e o
# que uma versao antiga criou como root volta a ser seu.
# Sem sudo: quem troca o dono e um container de passagem.
set -uo pipefail
cd "$(dirname "$0")/.."

# o dono como o container enxerga, a mesma regra do git() em liga/banco.py
# (no Docker rootless ele aparece como root, e o Airflow segue como root)
saida=$(docker compose run --rm --no-deps -T -u 0:0 --entrypoint bash airflow -c '
  dono=$(stat -c %u:%g /opt/dataops); uid=${dono%:*}; resto=0
  if [ "$uid" != 0 ]; then
    find /opt/dataops -user 0 -exec chown -h "$dono" {} + >&2 || resto=1
    find /opt/airflow/logs ! -user "$uid" -exec chown -h "$dono" {} + >&2 || resto=1
  fi
  echo "$dono $resto"') || { echo "  Não consegui ver de quem é a pasta do curso. Rode make diagnostico."; exit 1; }
read -r dono resto <<< "$(tail -n 1 <<< "$saida")"
[[ "$dono" =~ ^[0-9]+:[0-9]+$ ]] || { echo "  Não consegui ver de quem é a pasta do curso. Rode make diagnostico."; exit 1; }

tmp=".env.dono.$$"
{ grep -v "^DONO_UID=" .env || [ $? -eq 1 ]; printf 'DONO_UID=%s\n' "${dono%:*}"; } > "$tmp" \
  && mv "$tmp" .env || { rm -f "$tmp"; exit 1; }

if [ "$resto" != 0 ]; then
  echo "  Alguns arquivos continuam como root. Nesta pasta, rode: sudo chown -R \"\$(id -u):\$(id -g)\" ."
fi
