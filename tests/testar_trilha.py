# -*- coding: utf-8 -*-
"""
Prova as conferencias da trilha, do zero:

    make testar-trilha args=--so-reprova   (publica) com nada feito, as etapas
                                           1 a 9 reprovam
    make testar-com-solucao SOLUCOES=...   (privada) aplica o gabarito de cada
                                           etapa e confere que passa

Precisa do laboratorio no ar (Postgres, Airflow, Prometheus e Grafana). Comeca
limpando os schemas do dbt, recarregando a origem e removendo os arquivos de
trabalho; na prova privada, ao fim, remove o que o gabarito gerou e volta para
o ramo original. A etapa 7 so reprova com o laboratorio novo: o Prometheus
guarda as metricas de cargas anteriores.
"""
import os
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga.banco import R, V, F, conexao, rodar          # noqa: E402
from liga import trilha                                  # noqa: E402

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


def so_reprova(estados):
    """Sem nada feito, cada etapa tem que REPROVAR. Conferencia que quebra
    (excecao) nao e reprovacao."""
    erros = []
    for e in trilha.CONTAM:
        nome = trilha.ETAPAS[e][0]
        try:
            passou = trilha.conferir_silencioso(e, estados)
        except Exception as erro:                  # noqa: BLE001
            erros.append("etapa %d (%s): a conferência quebrou: %s"
                         % (e, nome, (str(erro).splitlines() or [repr(erro)])[0][:150]))
            continue
        if passou:
            erros.append("etapa %d (%s): passou sem nada feito" % (e, nome))
        else:
            print("%s✅%s etapa %d reprova sem nada feito" % (V, F, e))
    if erros:
        for t in erros:
            print("%s❌ %s%s" % (R, t, F))
        return 1
    print("%s✅ As %d etapas reprovam sem nada feito.%s" % (V, len(trilha.CONTAM), F))
    return 0


def main():
    so = "--so-reprova" in sys.argv
    if not so:
        from liga import gabarito  # so existe na prova privada
    ramo = rodar("git -C %s rev-parse --abbrev-ref HEAD" % RAIZ)[1].strip()
    print("Limpando os schemas do dbt e recarregando a origem...")
    limpar()
    estados = {s: "healthy" for s in ("postgres", "airflow", "prometheus", "grafana")}
    if so:
        return so_reprova(estados)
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
