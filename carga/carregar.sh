#!/usr/bin/env bash
# Carrega a origem transacional (schema loja). Idempotente: refaz do zero,
# sempre com os mesmos dados (semente fixa, datas fixas). Com --se-preciso (make
# subir) nao recarrega a origem que ja esta no banco.
set -euo pipefail
cd "$(dirname "$0")/.."
python carga/gerar_fonte.py "$@"
