#!/usr/bin/env bash
# Carrega a origem transacional (schema loja). Idempotente: refaz do zero,
# sempre com os mesmos dados (semente fixa, datas fixas).
set -euo pipefail
cd "$(dirname "$0")/.."
python carga/gerar_fonte.py
