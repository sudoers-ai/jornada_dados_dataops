# -*- coding: utf-8 -*-
"""Nada na pasta do curso pode ter outro dono que nao o dela: o que o Airflow
grava como root, o aluno nao consegue salvar nem apagar. Roda dentro do
container do Airflow (make testar-cenarios e make testar-voltar)."""
import os
import sys

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
dono = os.stat(RAIZ).st_uid

alheios = []
for pasta, subpastas, nomes in os.walk(RAIZ):
    for nome in subpastas + nomes:
        caminho = os.path.join(pasta, nome)
        if os.lstat(caminho).st_uid != dono:
            alheios.append(os.path.relpath(caminho, RAIZ))

if alheios:
    print("❌ %d arquivo(s) com outro dono, que o aluno nao salva:" % len(alheios))
    for caminho in sorted(alheios)[:20]:
        print("   " + caminho)
    sys.exit(1)
print("✅ tudo na pasta do curso é do dono dela")
