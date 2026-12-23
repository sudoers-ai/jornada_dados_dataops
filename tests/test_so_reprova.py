#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""A prova publica da trilha (testar_trilha.py --so-reprova) roda sem o
gabarito e falha se uma etapa passa, ou quebra, sem nada feito. Sem banco: a
liga e trocada por dubles."""
import ast
import contextlib
import importlib.util
import io
import os
import re
import sys
import types

AQUI = os.path.dirname(os.path.abspath(__file__))

banco = types.ModuleType("liga.banco")
banco.R = banco.V = banco.F = ""
banco.conexao = None
banco.rodar = lambda comando, timeout=600: (0, "main")
banco.git = lambda *args: (0, "main")
banco.RAIZ = banco.A = banco.C = banco.N = ""
banco.valor = banco.ambiente = None
trilha = types.ModuleType("liga.trilha")
trilha.CONTAM = [1, 2]
trilha.ETAPAS = {1: ("Git e revisao", None), 2: ("Testes de dados", None)}
liga = types.ModuleType("liga")
liga.banco, liga.trilha = banco, trilha
sys.modules.update({"liga": liga, "liga.banco": banco, "liga.trilha": trilha})

spec = importlib.util.spec_from_file_location("testar_trilha", os.path.join(AQUI, "testar_trilha.py"))
teste = importlib.util.module_from_spec(spec)
spec.loader.exec_module(teste)

# o duble nao pode tocar no banco nem no trabalho de quem roda as provas
chamadas = []
teste.limpar = lambda: chamadas.append("limpar")


def quebra():
    raise RuntimeError("servico fora do ar")


def rodar(etapas):
    trilha.conferir_silencioso = lambda e, estados: etapas[e]()
    sys.argv = ["testar_trilha.py", "--so-reprova"]
    saida = io.StringIO()
    with contextlib.redirect_stdout(saida):
        codigo = teste.main()
    return codigo, saida.getvalue()


# testar_trilha.py e publico: nenhum texto dele pode servir de entrega para a
# etapa 3 (o que passa a etapa mora na pasta privada)
with open(os.path.join(AQUI, "testar_trilha.py"), encoding="utf-8") as fh:
    textos = [n.value for n in ast.walk(ast.parse(fh.read()))
              if isinstance(n, ast.Constant) and isinstance(n.value, str)]
# a mesma expressao que a etapa 3 usa (o "trilha" acima e um duble)
spec = importlib.util.spec_from_file_location("trilha_real", os.path.join(AQUI, "..", "liga", "trilha.py"))
real = importlib.util.module_from_spec(spec)
spec.loader.exec_module(real)
entrega = [t for t in textos if real.RODA_TESTES.search(t)]
assert not entrega, "tests/testar_trilha.py traz texto que passa a etapa 3 (%d trecho(s))" % len(entrega)

# o modelo que o aluno copia para a etapa 3 tambem e publico: a dica dele nao
# pode trazer a linha de comando pronta
with open(os.path.join(AQUI, "..", "ci", "promover.exemplo.sh"), encoding="utf-8") as fh:
    prontas = [l for l in fh.read().splitlines()
               if re.search(r"/dbt\b.*\b(build|test)\b|\bdbt\s+(build|test)\s+-", l)]
assert not prontas, "ci/promover.exemplo.sh entrega o comando da etapa 3 (%d linha(s))" % len(prontas)

codigo, saida = rodar({1: lambda: False, 2: lambda: False})
assert codigo == 0 and chamadas, "as duas reprovam vazias e o teste falhou:\n" + saida
codigo, saida = rodar({1: lambda: False, 2: lambda: True})
assert codigo == 1 and "etapa 2 (Testes de dados): passou" in saida, saida
codigo, saida = rodar({1: lambda: False, 2: quebra})
assert codigo == 1 and "etapa 2 (Testes de dados): a conferência quebrou" in saida, saida
print("✅ prova publica da trilha: sem gabarito, so aceita etapa que reprova")
