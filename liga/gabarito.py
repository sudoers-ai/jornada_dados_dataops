# -*- coding: utf-8 -*-
"""
Aplica a resposta pronta de uma etapa da trilha:

    make gabarito e=2

Copia os artefatos de referencia (a pasta gabarito/) para onde o aluno
trabalha, roda o que a etapa precisa (a carga, o backfill) e confere. E a
"cola" do passo a passo: util para destravar, e o que o make testar-trilha usa.

As respostas da trilha sao publicas de proposito (e um tutorial guiado). As
solucoes dos CHAMADOS do dia a dia, essas sim, ficam fora do repositorio.
"""
import json
import os
import shutil
import sys

from liga.banco import RAIZ, V, C, R, F, rodar, git
from liga import trilha

DBT = "/opt/dbt-venv/bin/dbt"
PROJETO = os.path.join(RAIZ, "dbt_project")
GAB = os.path.join(RAIZ, "gabarito")


def _cp(origem, destino):
    alvo = os.path.join(RAIZ, destino)
    os.makedirs(os.path.dirname(alvo), exist_ok=True)
    shutil.copyfile(os.path.join(GAB, origem), alvo)
    print("  %s→%s %s" % (C, F, destino))


def _carga(dia):
    cod, saida = rodar("airflow dags test carga_noturna %s 2>&1" % dia, timeout=900)
    if cod != 0:
        print(saida[-1500:])
    return cod == 0


def aplicar(e):
    e = int(e)
    if e == 1:
        _cp("revisao.md", "revisao/revisao.md")
        if git("rev-parse", "--abbrev-ref", "HEAD")[1] in ("main", "master", "HEAD"):
            if git("switch", "-c", "aula/carga-noturna")[0] != 0:
                git("switch", "aula/carga-noturna")
    elif e == 2:
        for n in os.listdir(os.path.join(GAB, "tests")):
            _cp(os.path.join("tests", n), os.path.join("dbt_project", "tests", n))
        _carga("2026-08-30")
    elif e == 3:
        _cp("promover.sh", "ci/promover.sh")
        os.chmod(os.path.join(RAIZ, "ci/promover.sh"), 0o755)
        _cp("ci.yml", ".github/workflows/ci.yml")
    elif e == 4:
        _carga("2026-08-30")
    elif e == 5:
        _cp("retentativas.json", "config/retentativas.json")
    elif e == 6:
        for d in range(1, 32):
            if not _carga("2026-08-%02d" % d):
                return False
    elif e == 7:
        _carga("2026-08-30")
    elif e == 8:
        _cp("slo.sql", "ops/slo.sql")
        _carga("2026-08-30")
    elif e == 9:
        _cp("runbook.md", "docs/runbook.md")
        _carga("2026-08-30")
    else:
        print("%s❌ Não há gabarito para a etapa %s.%s As etapas vão de 1 a 9." % (R, e, F))
        return False
    print("%s✅ Gabarito da etapa %d aplicado.%s" % (V, e, F))
    return True


def main(args):
    if not args:
        print("uso: make gabarito e=N   (N de 1 a 9)")
        return 2
    e = args[0]
    if not aplicar(e):
        return 1
    estados = {s: "healthy" for s in ("postgres", "airflow", "prometheus", "grafana")}
    return trilha.conferir(e, estados)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
