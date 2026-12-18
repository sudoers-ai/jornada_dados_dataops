# -*- coding: utf-8 -*-
"""
Testa os chamados do dia a dia (cenarios/), do jeito que o aluno faria.

    make testar-cenarios            abre, reprova, pede as dicas e desfaz cada chamado
    make testar-cenarios s=PASTA    e tambem aplica PASTA/<c>.sql (e <c>.errada.sql)

As solucoes NAO ficam neste repositorio, que e publico. O estado do aluno
(.cenarios.json) e os modelos cenario_*.sql sao devolvidos no fim. Falha se um
chamado nao abre, se a conferencia passa sem resolver, se a solucao nao passa,
se a resposta errada passa, se a origem mudou, ou se o desfazer deixa sobra.
"""
import contextlib
import io
import os
import re
import shutil
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from liga import cenarios                          # noqa: E402
from liga.banco import R, V, F, C, conexao         # noqa: E402

ANSI = re.compile(r"\x1b\[[0-9;]*m")


def rodar(*args):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        codigo = cenarios.main(list(args))
    saida = ANSI.sub("", buf.getvalue())
    linhas = [l.strip() for l in saida.splitlines() if l.strip()]
    return codigo, (linhas[-1] if linhas else "")


def aplicar_modelo(c, caminho):
    os.makedirs(cenarios.MODELOS, exist_ok=True)
    shutil.copyfile(caminho, cenarios.modelo_do_aluno(c))


def tabelas_cenario():
    con = conexao()
    try:
        cur = con.cursor()
        cur.execute("SELECT table_name FROM information_schema.tables "
                    "WHERE table_name LIKE 'cenario_%%' ORDER BY 1")
        return [x[0] for x in cur.fetchall()]
    finally:
        con.close()


def main():
    solucoes = sys.argv[sys.argv.index("--solucoes") + 1] if "--solucoes" in sys.argv else None
    guarda_estado = os.path.join(RAIZ, ".cenarios.teste.bak")
    if os.path.isfile(cenarios.ESTADO):
        shutil.copy2(cenarios.ESTADO, guarda_estado)

    erros = []

    def falhou(c, texto):
        erros.append("%s: %s" % (c, texto))
        print("  %s❌ %s: %s%s" % (R, c, texto, F))

    tem = []
    try:
        rodar("abrir", "0")
        if cenarios.guarda():
            falhou("-", "a origem (schema loja) não está carregada: rode make carregar")
        tem = [c for c in cenarios.existentes() if c[0] == "j"]
        if not tem:
            falhou("-", "nenhum chamado Júnior em cenarios/")
        for c in tem:
            t = cenarios.ler(c, "chamado.md")
            if not re.search(r"^\*\*De:\*\*", t, re.M) or not t.startswith("# "):
                falhou(c, "chamado.md sem '# Titulo' ou sem '**De:**'")
            for arq in ("dica1.md", "dica2.md", "dica3.md", "modelo.sql", "conferir.sql"):
                if not os.path.isfile(os.path.join(cenarios.PASTA, c, arq)):
                    falhou(c, "falta cenarios/%s/%s" % (c, arq))
            # conferir com o chamado fechado: tem que recusar
            if rodar("conferir", c)[0] == 0:
                falhou(c, "a conferência passou com o chamado fechado")
            # abrir
            cod, ultima = rodar("abrir", c)
            if cod != 0:
                falhou(c, "não abriu: " + ultima)
                continue
            # conferir recem-aberto: tem que reprovar
            cod, ultima = rodar("conferir", c)
            if cod == 0 or not ultima.startswith("❌"):
                falhou(c, "a conferência passou sem resolver")
            else:
                print("  %s✅%s %s reprova o problema: %s%s%s" % (V, F, c, C, ultima, F))
            for n in range(1, 4):
                if rodar("dica", c)[0] != 0:
                    falhou(c, "make dica falhou na dica %d" % n)
            if solucoes:
                sol = os.path.join(RAIZ, solucoes, c + ".sql")
                if not os.path.isfile(sol):
                    falhou(c, "sem solução em %s" % sol)
                else:
                    aplicar_modelo(c, sol)
                    cod, ultima = rodar("conferir", c)
                    if cod != 0:
                        falhou(c, "a solução não passou: " + ultima)
                    else:
                        print("  %s✅%s %s aprova a solução" % (V, F, c))
                errada = os.path.join(RAIZ, solucoes, c + ".errada.sql")
                if os.path.isfile(errada):
                    aplicar_modelo(c, errada)
                    cod, ultima = rodar("conferir", c)
                    if cod == 0:
                        falhou(c, "a resposta errada passou")
                    else:
                        print("  %s✅%s %s reprova a resposta errada" % (V, F, c))
        rodar("abrir", "0")
        sobra = tabelas_cenario()
        if sobra:
            falhou("c=0", "o desfazer deixou tabela(s): " + ", ".join(sobra))
        if cenarios.guarda():
            falhou("-", "a origem (schema loja) mudou durante o teste")
    finally:
        rodar("abrir", "0")
        for c in cenarios.existentes():
            alvo = cenarios.modelo_do_aluno(c)
            if os.path.isfile(alvo):
                os.remove(alvo)
        if os.path.isfile(guarda_estado):
            shutil.copy2(guarda_estado, cenarios.ESTADO)
            os.remove(guarda_estado)
        elif os.path.isfile(cenarios.ESTADO):
            os.remove(cenarios.ESTADO)

    print()
    if erros:
        print("%s❌ %d problema(s) nos chamados.%s" % (R, len(erros), F))
        return 1
    print("%s✅ %d chamado(s) testados%s.%s" % (V, len(tem), " com as soluções" if solucoes else "", F))
    return 0


if __name__ == "__main__":
    sys.exit(main())
