# -*- coding: utf-8 -*-
"""
Executa a trilha inteira, do zero, aplicando o gabarito de cada etapa (1 a 9)
e conferindo que cada uma passa. Ferramenta de quem MANTEM o repositorio:

    make testar-trilha

Precisa do laboratorio no ar (Postgres, Airflow, Prometheus e Grafana). Comeca
limpando os schemas do dbt e recarregando a origem; ao fim, remove os arquivos
de trabalho que o gabarito gerou e volta para o ramo original.
"""
import os
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga.banco import R, V, F, conexao, rodar          # noqa: E402
from liga import gabarito, trilha                        # noqa: E402

TRABALHO = ["revisao/revisao.md", "config/retentativas.json", "ci/promover.sh",
            ".github/workflows/ci.yml", "ops/slo.sql", "docs/runbook.md"]


def limpar():
    con = conexao()
    try:
        cur = con.cursor()
        for s in ("dev", "homolog", "prod"):
            cur.execute("DROP SCHEMA IF EXISTS %s CASCADE; CREATE SCHEMA %s" % (s, s))
        cur.execute("DROP SCHEMA IF EXISTS ops CASCADE; CREATE SCHEMA ops")
    finally:
        con.close()
    subprocess.run("bash carga/carregar.sh", shell=True, cwd=RAIZ, check=True)
    for rel in TRABALHO:
        p = os.path.join(RAIZ, rel)
        if os.path.isfile(p):
            os.remove(p)
    t = os.path.join(RAIZ, "dbt_project", "tests")
    if os.path.isdir(t):
        shutil.rmtree(t)


def main():
    ramo = rodar("git -C %s rev-parse --abbrev-ref HEAD" % RAIZ)[1].strip()
    print("Limpando os schemas do dbt e recarregando a origem...")
    limpar()
    estados = {s: "healthy" for s in ("postgres", "airflow", "prometheus", "grafana")}
    try:
        for e in trilha.CONTAM:
            if not gabarito.aplicar(e):
                print("%s❌ Gabarito da etapa %d falhou.%s" % (R, e, F))
                return 1
            if trilha.conferir(e, estados) != 0:
                print("%s❌ Etapa %d não conferiu depois do gabarito.%s" % (R, e, F))
                return 1
    finally:
        for rel in TRABALHO:
            p = os.path.join(RAIZ, rel)
            if os.path.isfile(p):
                os.remove(p)
        t = os.path.join(RAIZ, "dbt_project", "tests")
        if os.path.isdir(t):
            shutil.rmtree(t)
        if ramo and ramo not in ("HEAD", ""):
            rodar("git -C %s switch %s 2>/dev/null" % (RAIZ, ramo))
    print("%s✅ Trilha inteira aplicada e conferida (etapas 1 a 9).%s" % (V, F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
