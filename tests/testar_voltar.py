# -*- coding: utf-8 -*-
"""
Parar e voltar outro dia nao apaga nada do aluno (roda no container, com o
laboratorio no ar e a carga noturna ja rodada):

    make testar-voltar

antes   confere que as views do dbt e as metricas da etapa 7 existem, e cria uma
        view do aluno sobre a origem, num schema so do teste
depois  tudo isso continua la
apagar  remove o schema do teste
"""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from liga import trilha                        # noqa: E402
from liga.banco import ambiente, conexao       # noqa: E402

VIEWS = ["%s.stg_%s" % (ambiente(), t) for t in ("clientes", "produtos", "pedidos", "itens")]


def executar(sql):
    con = conexao()
    try:
        con.cursor().execute(sql)
    finally:
        con.close()


def faltas(views):
    r = ["a view %s" % v for v in views if not trilha.tabela_existe(v)]
    # o Prometheus coleta a cada 15 s: a medida da carga pode ainda nao ter chegado
    for _ in range(20):
        ruins = [t for ok, t in trilha.verificar_e7({}) if not ok]
        if not ruins:
            break
        time.sleep(3)
    return r + ["a etapa 7: " + t for t in ruins]


def main(passo):
    if passo in ("antes", "apagar"):
        executar("DROP SCHEMA IF EXISTS teste_voltar CASCADE")
    if passo == "apagar":
        return 0
    if passo == "antes":
        f = faltas(VIEWS)
        if f:
            print("❌ rode a carga antes (make dag d=2026-08-30). Falta: %s" % "; ".join(f))
            return 1
        executar("CREATE SCHEMA teste_voltar")
        executar("CREATE VIEW teste_voltar.por_status AS SELECT status, count(*) AS n FROM loja.pedidos GROUP BY 1")
        return 0
    f = faltas(VIEWS + ["teste_voltar.por_status"])
    if f:
        print("❌ parar e voltar perdeu: %s" % "; ".join(f))
        return 1
    print("✅ as views e as metricas da carga continuam la")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
