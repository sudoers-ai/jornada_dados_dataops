# -*- coding: utf-8 -*-
"""
Confere que o eco do Makefile mostra ao aluno os enderecos REAIS dos servicos
(Airflow, Grafana, Prometheus), e nao um "http://localhost:" sem porta por
escape de $ errado no Makefile. Roda sem Docker: 'make -n subir' revela as
linhas que a receita mandaria ao shell, e cada uma e entao RODADA pelo proprio
shell para ver o texto final que o aluno le.

    python tests/test_eco_endereco.py   (ou pytest)
"""
import os
import re
import subprocess
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# servico ecoado -> variavel de porta no .env.example
SERVICOS = {
    "Airflow": "PORTA_AIRFLOW",
    "Grafana": "PORTA_GRAFANA",
    "Prometheus": "PORTA_PROMETHEUS",
}


def portas_do_curso():
    """As portas que o curso usa, lidas de .env.example (o padrao do compose)."""
    with open(os.path.join(RAIZ, ".env.example"), encoding="utf-8") as fh:
        texto = fh.read()
    portas = {}
    for servico, var in SERVICOS.items():
        m = re.search(r"^%s=(\d+)" % var, texto, re.M)
        assert m, ".env.example precisa definir %s" % var
        portas[servico] = m.group(1)
    return portas


def enderecos_ecoados():
    """O texto final que 'make subir' mostraria: 'make -n' da as linhas, e o
    shell as executa (sem as PORTAs no ambiente, caindo no padrao do curso)."""
    seco = subprocess.run(
        ["make", "-n", "subir"], cwd=RAIZ,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    ).stdout.decode("utf-8", "replace")
    ambiente = {k: v for k, v in os.environ.items()
                if k not in SERVICOS.values()}
    achados = []
    for linha in seco.splitlines():
        if "http://localhost" not in linha:
            continue
        saida = subprocess.run(
            ["bash", "-c", linha], cwd=RAIZ, env=ambiente,
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        ).stdout.decode("utf-8", "replace")
        achados += re.findall(r"http://localhost:\S+", saida)
    return achados


def test_eco_mostra_os_enderecos_reais():
    portas = portas_do_curso()
    esperados = {"http://localhost:%s" % p for p in portas.values()}
    achados = enderecos_ecoados()
    assert achados, "make subir nao ecoa nenhum endereco"
    for end in achados:
        assert "localhost:$" not in end and end[-1:] != ":", (
            "make subir ecoa %r (escape de $ errado no Makefile)" % end)
    assert set(achados) == esperados, (
        "make subir ecoa %r, esperado %r (as portas que o README manda abrir)"
        % (sorted(set(achados)), sorted(esperados)))


if __name__ == "__main__":
    try:
        test_eco_mostra_os_enderecos_reais()
    except AssertionError as e:
        print("\033[91m[X]\033[0m", e)
        sys.exit(1)
    print("\033[92m[OK] O eco do Makefile mostra os enderecos reais.\033[0m")
