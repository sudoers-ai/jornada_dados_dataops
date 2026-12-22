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


QUEBRADO = os.path.join(RAIZ, "dbt_project", "models", "marts", "cenario_trava.sql")


def carga_vermelha_termina():
    """Com retentativas ligadas (etapa 5), a carga na mao que falha tem que acabar."""
    with open(QUEBRADO, "w", encoding="utf-8") as fh:
        fh.write("select coluna_que_nao_existe from {{ ref('stg_pedidos') }}\n")
    try:
        cod, _ = rodar("timeout 240 airflow dags test carga_noturna 2026-08-30 2>&1")
    finally:
        os.remove(QUEBRADO)
    if cod == 124:
        print("%s❌ A carga com tarefa vermelha não terminou em 240 s.%s" % (R, F))
        return False
    print("%s✅%s a carga com tarefa vermelha termina" % (V, F))
    return True


def main():
    ramo = rodar("git -C %s rev-parse --abbrev-ref HEAD" % RAIZ)[1].strip()
    print("Limpando os schemas do dbt e recarregando a origem...")
    limpar()
    estados = {s: "healthy" for s in ("postgres", "airflow", "prometheus", "grafana")}
    furos = 0
    try:
        for e in trilha.CONTAM:
            if not gabarito.aplicar(e):
                print("%s❌ Gabarito da etapa %d falhou.%s" % (R, e, F))
                return 1
            if trilha.conferir(e, estados) != 0:
                print("%s❌ Etapa %d não conferiu depois do gabarito.%s" % (R, e, F))
                return 1
            if e == 5:
                furos += not carga_vermelha_termina()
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
    if furos:
        print("%s❌ %d prova(s) da carga na mão falharam.%s" % (R, furos, F))
        return 1
    print("%s✅ Trilha inteira aplicada e conferida (etapas 1 a 9).%s" % (V, F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
