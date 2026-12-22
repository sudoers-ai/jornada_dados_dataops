# -*- coding: utf-8 -*-
"""
Confere que a etapa 2 mostra ao aluno o erro REAL do dbt, e nao so "a carga nao
rodou". Roda sem Docker: o dbt e o banco sao simulados, com a saida no formato
do dbt 1.8 (cores e hora incluidas).

    python tests/test_erro_dbt.py   (ou pytest)
"""
import contextlib
import io
import os
import sys
import tempfile
import types

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

try:
    import psycopg2                            # noqa: F401
except ImportError:                            # fora do container: nao ha banco aqui
    sys.modules["psycopg2"] = types.ModuleType("psycopg2")

from liga import trilha                        # noqa: E402

HORA = "\x1b[0m12:00:00  "
ESCRITA = [
    HORA + "  Database Error in test sem_pedido_no_futuro (tests/sem_pedido_no_futuro.sql)",
    '  syntax error at or near "selec"',
    "  LINE 7: selec * from prod.stg_pedidos",
    "          ^",
    "  compiled Code at target/run/liga_dataops/tests/sem_pedido_no_futuro.sql",
]
SEM_TABELA = [
    HORA + "  Database Error in test frescor_gold (tests/frescor_gold.sql)",
    '  relation "prod.fct_pedidos_dia" does not exist',
    "  LINE 9: from prod.fct_pedidos_dia",
    "  compiled Code at target/run/liga_dataops/tests/frescor_gold.sql",
]
COMPILACAO = [
    HORA + "Encountered an error:",
    "Compilation Error in test a (tests/a.sql)",
    "  Expected an expression, got 'end of statement block'",
    "    line 1",
]


def saida(*blocos):
    linhas = [HORA + "Running with dbt=1.8.2", HORA + "\x1b[31mCompleted with 1 error and 0 warnings:\x1b[0m"]
    for b in blocos:
        linhas += [HORA] + b
    linhas += [HORA, HORA + "Done. PASS=0 WARN=0 ERROR=2 SKIP=0 TOTAL=2"]
    return "\n".join(linhas) + "\n"


def conferir_etapa_2(texto_dbt, carga_rodou):
    """O que o 'make conferir e=2' imprime com essa saida do dbt."""
    guardado = {n: getattr(trilha, n) for n in ("RAIZ", "rodar", "tabela_existe")}
    with tempfile.TemporaryDirectory() as tmp:
        pasta = os.path.join(tmp, "dbt_project", "tests")
        os.makedirs(pasta)
        for nome in ("sem_pedido_no_futuro.sql", "frescor_gold.sql"):
            open(os.path.join(pasta, nome), "w").close()
        trilha.RAIZ = tmp
        trilha.rodar = lambda comando: (1, texto_dbt)
        trilha.tabela_existe = lambda nome: carga_rodou
        tela = io.StringIO()
        try:
            with contextlib.redirect_stdout(tela):
                assert trilha.conferir(2, {"airflow": "healthy"}) == 1
        finally:
            for nome, valor in guardado.items():
                setattr(trilha, nome, valor)
    return tela.getvalue()


def test_erro_de_escrita_antes_da_primeira_carga():
    tela = conferir_etapa_2(saida(ESCRITA, SEM_TABELA), carga_rodou=False)
    assert 'syntax error at or near "selec"' in tela, tela
    assert "sem_pedido_no_futuro.sql" in tela, tela
    assert "a carga ainda não rodou" not in tela, tela
    # o ^ continua embaixo do ponto do erro, e o caminho do SQL compilado fica fora
    assert "\n        LINE 7: selec * from prod.stg_pedidos\n                ^\n" in tela, tela
    assert "compiled" not in tela, tela


def test_erro_de_compilacao_antes_da_primeira_carga():
    tela = conferir_etapa_2(saida(COMPILACAO), carga_rodou=False)
    assert "Expected an expression" in tela, tela
    assert "a carga ainda não rodou" not in tela, tela


def test_so_falta_a_tabela():
    tela = conferir_etapa_2(saida(SEM_TABELA), carga_rodou=False)
    assert "a carga ainda não rodou" in tela, tela
    assert 'o dbt disse: relation "prod.fct_pedidos_dia" does not exist' in tela, tela


def test_erro_depois_da_carga():
    tela = conferir_etapa_2(saida(ESCRITA), carga_rodou=True)
    assert 'syntax error at or near "selec"' in tela, tela
    # o resumo no fim e uma linha so
    assert tela.rstrip().splitlines()[-1].endswith("Ainda não: dbt test falhou\x1b[0m"), tela


def test_saida_sem_relato_reconhecido():
    tela = conferir_etapa_2("bash: dbt: comando nao encontrado\n", carga_rodou=False)
    assert "comando nao encontrado" in tela, tela


if __name__ == "__main__":
    falhas = 0
    for nome, teste in sorted(globals().items()):
        if nome.startswith("test_"):
            try:
                teste()
            except AssertionError:
                falhas += 1
                print("\033[91m[X]\033[0m", nome)
    if falhas:
        sys.exit(1)
    print("\033[92m[OK] A etapa 2 mostra o erro do dbt.\033[0m")
