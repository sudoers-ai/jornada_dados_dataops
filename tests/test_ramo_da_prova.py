#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A prova completa (testar_trilha.py) duas vezes no mesmo clone: o ramo que a
etapa 1 cria sai no fim, a segunda prova testa o codigo novo e um ramo com
commits proprios nao e apagado. Sem banco: a liga e o gabarito sao dubles, o
git e de verdade, num repositorio temporario."""
import contextlib
import importlib.util
import io
import os
import subprocess
import sys
import tempfile
import types

AQUI = os.path.dirname(os.path.abspath(__file__))
RAMO = "aula/carga-noturna"
repo = tempfile.mkdtemp()


def git(*args):
    p = subprocess.run(["git", "-C", repo, "-c", "user.name=Teste",
                        "-c", "user.email=teste@jornada.invalid"] + list(args),
                       text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.strip()


def commit(texto):
    assert git("commit", "--allow-empty", "-qm", texto)[0] == 0
    return git("rev-parse", "HEAD")[1]


testadas = []          # o commit em que a etapa 1 foi provada, a cada rodada


def aplicar(e):
    # o mesmo que o gabarito faz na etapa 1
    if git("rev-parse", "--abbrev-ref", "HEAD")[1] in ("main", "master", "HEAD"):
        if git("switch", "-q", "-c", RAMO)[0] != 0:
            git("switch", "-q", RAMO)
    testadas.append(git("rev-parse", "HEAD")[1])
    return True


banco = types.ModuleType("liga.banco")
banco.R = banco.V = banco.F = ""
banco.conexao = banco.rodar = None
banco.git = git
trilha = types.ModuleType("liga.trilha")
trilha.CONTAM = [1]
trilha.ETAPAS = {1: ("Git e revisao", None)}
trilha.conferir_silencioso = lambda e, estados: False
trilha.conferir = lambda e, estados: 0
gabarito = types.ModuleType("liga.gabarito")
gabarito.PODE, gabarito.aplicar = {}, aplicar
liga = types.ModuleType("liga")
liga.banco, liga.trilha, liga.gabarito = banco, trilha, gabarito
sys.modules.update({"liga": liga, "liga.banco": banco, "liga.trilha": trilha, "liga.gabarito": gabarito})

spec = importlib.util.spec_from_file_location("testar_trilha", os.path.join(AQUI, "testar_trilha.py"))
teste = importlib.util.module_from_spec(spec)
spec.loader.exec_module(teste)
teste.RAIZ, teste.NAO_PODE, teste.limpar = repo, {}, lambda: None
sys.argv = ["testar_trilha.py"]


def rodar():
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        codigo = teste.main()
    return codigo, saida.getvalue()


def existe():
    return git("rev-parse", "--verify", "-q", "refs/heads/" + RAMO)[0] == 0


os.mkdir(os.path.join(repo, "gabarito"))          # na prova real vem da pasta privada
open(os.path.join(repo, "gabarito", "revisao.md"), "w").close()

assert git("init", "-q")[0] == 0 and git("symbolic-ref", "HEAD", "refs/heads/main")[0] == 0
commit("um")
codigo, saida = rodar()
assert codigo == 0 and not existe(), "o ramo que a prova criou ficou no clone:\n" + saida

novo = commit("dois")
codigo, saida = rodar()
assert testadas[-1] == novo, "a segunda prova testou codigo velho"

# sobra de uma prova anterior, sem commit proprio: nao pode puxar para tras
git("branch", "-f", RAMO, "HEAD")
novo = commit("tres")
codigo, saida = rodar()
assert codigo == 0 and testadas[-1] == novo and not existe(), "sobra de ramo levou a codigo velho:\n" + saida

# ramo com trabalho proprio: a prova para, sem apagar
git("switch", "-q", "-c", RAMO)
dele = commit("trabalho no ramo")
git("switch", "-q", "main")
rodadas = len(testadas)
codigo, saida = rodar()
assert codigo == 1 and len(testadas) == rodadas and RAMO in saida, saida
assert git("rev-parse", RAMO)[1] == dele, "o ramo com commits foi mexido"

# quem ja esta no ramo continua nele
git("switch", "-q", RAMO)
codigo, saida = rodar()
assert codigo == 0 and git("rev-parse", "--abbrev-ref", "HEAD")[1] == RAMO and existe(), saida

# clone sem ramo (detached, como num CI): volta para o mesmo commit
git("switch", "-q", "main")
git("branch", "-q", "-D", RAMO)
git("switch", "-q", "--detach", "HEAD")
aqui = git("rev-parse", "HEAD")[1]
codigo, saida = rodar()
assert codigo == 0 and not existe() and git("rev-parse", "HEAD")[1] == aqui, saida

subprocess.run(["rm", "-rf", repo], check=True)
print("✅ prova completa repetida: o ramo da etapa 1 nao sobra nem leva a codigo velho")
