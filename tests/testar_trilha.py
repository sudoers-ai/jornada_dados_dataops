# -*- coding: utf-8 -*-
"""
Prova as conferencias da trilha, do zero:

    make testar-trilha args=--so-reprova   (publica) com nada feito, as etapas
                                           1 a 9 reprovam
    make testar-com-solucao SOLUCOES=...   (privada) aplica o gabarito de cada
                                           etapa e confere que passa

Precisa do laboratorio no ar (Postgres, Airflow, Prometheus e Grafana). Comeca
limpando os schemas do dbt, recarregando a origem e removendo os arquivos de
trabalho; na prova privada, ao fim, remove o que o gabarito gerou, volta para o
ramo original e tira o ramo que a etapa 1 criou. A etapa 7 so reprova sem
metricas de cargas anteriores (o make testar-sem-solucao as zera).
"""
import os
import shutil
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga.banco import R, V, F, conexao, rodar, git     # noqa: E402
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


# (prova privada: as origens em gabarito/ vem de trilha_privada.sh)
# o que um aluno entrega sem fazer a etapa: (nome, {destino: origem})
NAO_PODE = {
    3: [("modelos sem completar", {"ci/promover.sh": "ci/promover.exemplo.sh",
                                    ".github/workflows/ci.yml": ".github/workflows/ci.exemplo.yml"}),
        ("esteira sem completar", {"ci/promover.sh": "gabarito/promover.sh",
                                   ".github/workflows/ci.yml": ".github/workflows/ci.exemplo.yml"})],
    6: [("uma carga so, sem backfill", {})],
    8: [("modelo sem completar", {"ops/slo.sql": "ops/slo.exemplo.sql"})],
    9: [("modelo sem completar", {"docs/runbook.md": "docs/runbook.exemplo.md"})],
}
# o que tambem tem que passar, escrito de outro jeito, vem da pasta privada
# (gabarito.PODE): texto que passa uma etapa nao fica no repositorio publico
QUEBRADO = os.path.join(RAIZ, "dbt_project", "models", "marts", "cenario_trava.sql")


def reprova_sem_fazer(e, estados):
    ok = True
    casos = list(NAO_PODE.get(e, []))
    # a etapa 1 so tem como reprovar o ramo quando o teste parte do main
    if e == 1 and git("rev-parse", "--abbrev-ref", "HEAD")[1] in ("main", "master"):
        casos.append(("revisao preenchida, mas no main", {"revisao/revisao.md": "gabarito/revisao.md"}))
    for nome, arquivos in casos:
        for destino, origem in arquivos.items():
            os.makedirs(os.path.dirname(os.path.join(RAIZ, destino)), exist_ok=True)
            shutil.copyfile(os.path.join(RAIZ, origem), os.path.join(RAIZ, destino))
        if trilha.conferir_silencioso(e, estados):
            print("%s❌ Etapa %d passou com: %s.%s" % (R, e, nome, F))
            ok = False
        else:
            print("%s✅%s etapa %d reprova: %s" % (V, F, e, nome))
    return ok


def passa_quando_faz(e, estados, pode):
    ok = True
    for nome, arquivos in pode.get(e, []):
        for destino, conteudo in arquivos.items():
            os.makedirs(os.path.dirname(os.path.join(RAIZ, destino)), exist_ok=True)
            with open(os.path.join(RAIZ, destino), "w", encoding="utf-8") as fh:
                fh.write(conteudo)
        if trilha.conferir_silencioso(e, estados):
            print("%s✅%s etapa %d passa com: %s" % (V, F, e, nome))
        else:
            print("%s❌ Etapa %d reprovou: %s.%s" % (R, e, nome, F))
            ok = False
    return ok


def carga_vermelha_termina():
    """Com retentativas ligadas (etapa 5), a carga na mao que falha tem que acabar."""
    with open(QUEBRADO, "w", encoding="utf-8") as fh:
        fh.write("select coluna_que_nao_existe from {{ ref('stg_pedidos') }}\n")
    try:
        cod, saida = rodar("timeout 240 airflow dags test carga_noturna 2026-08-30 2>&1")
    finally:
        os.remove(QUEBRADO)
    # verde (0), sem terminar (124) ou sem nem rodar (127) não prova nada
    if not (cod not in (0, 124) and "Marking task as FAILED" in saida):
        print(saida[-1500:])
        print("%s❌ A carga com o modelo quebrado tinha que terminar vermelha em até 240 s (saiu %d).%s"
              % (R, cod, F))
        return False
    print("%s✅%s a carga com tarefa vermelha termina" % (V, F))
    return True


# o ramo que o gabarito da etapa 1 cria (ou em que entra, se ja existir)
RAMO_DA_PROVA = "aula/carga-noturna"


def tem_ramo_da_prova():
    return git("rev-parse", "--verify", "--quiet", "refs/heads/" + RAMO_DA_PROVA)[0] == 0


def tirar_sobra_do_ramo():
    """Um ramo que sobrou levaria a prova para codigo velho. So sai o que nao tem
    commit proprio (`branch -d`); com trabalho nele, a prova nao comeca."""
    if not tem_ramo_da_prova():
        return True
    if git("merge-base", "--is-ancestor", RAMO_DA_PROVA, "HEAD")[0] == 0:
        return git("branch", "-d", RAMO_DA_PROVA)[0] == 0
    print("%s❌ O ramo %s tem commits que não estão aqui, e a prova entraria nele: junte ou "
          "renomeie antes.%s" % (R, RAMO_DA_PROVA, F))
    return False


def main():
    so = "--so-reprova" in sys.argv
    if not so:
        from liga import gabarito  # so existe na prova privada
    cod, ramo = git("rev-parse", "--abbrev-ref", "HEAD")
    ramo = ramo if cod == 0 else ""
    # so do main (ou sem ramo) a prova cria o ramo da etapa 1, e so ai ela o tira
    cria_ramo = not so and ramo in ("main", "master", "HEAD")
    if cria_ramo and not tirar_sobra_do_ramo():
        return 1
    # sem ramo (como num CI), volta para o commit
    volta = ["--detach", git("rev-parse", "HEAD")[1]] if ramo == "HEAD" else [ramo]
    print("Limpando os schemas do dbt e recarregando a origem...")
    limpar()
    estados = {s: "healthy" for s in ("postgres", "airflow", "prometheus", "grafana")}
    if so:
        return so_reprova(estados)
    furos = 0
    try:
        for e in trilha.CONTAM:
            furos += not reprova_sem_fazer(e, estados)
            furos += not passa_quando_faz(e, estados, gabarito.PODE)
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
        if ramo:
            git("switch", *volta)
        if cria_ramo and tem_ramo_da_prova():
            git("branch", "-d", RAMO_DA_PROVA)
    if furos:
        print("%s❌ %d prova(s) das conferências da trilha falharam.%s" % (R, furos, F))
        return 1
    print("%s✅ Trilha inteira aplicada e conferida (etapas 1 a 9).%s" % (V, F))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
