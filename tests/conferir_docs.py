# -*- coding: utf-8 -*-
"""
Confere se a documentacao e a estrutura do repositorio estao consistentes.
Roda SEM banco e SEM Docker:

    python3 tests/conferir_docs.py

O que e conferido:
  1. todo link relativo e toda imagem citada nos .md existe;
  2. todo `make <alvo>` citado existe no Makefile;
  3. todo `make conferir e=N` usa uma etapa de 0 a 9, e `c=<c>` um chamado real;
  4. cada etapa da trilha (01 a 09) tem README.md;
  5. cada chamado tem chamado.md (com '# Titulo' e '**De:**'), 3 dicas,
     modelo.sql e conferir.sql;
  6. os artefatos de gabarito usados por liga/gabarito.py existem.
"""
import os
import re
import sys
from urllib.parse import unquote

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V, R, F = "\033[92m", "\033[91m", "\033[0m"
erros = []
IGNORAR = {".git", "saida", "node_modules", ".ipynb_checkpoints", "target", "dbt_packages"}


def ler(caminho):
    with open(os.path.join(RAIZ, caminho), encoding="utf-8") as fh:
        return fh.read()


def arquivos(ext):
    for raiz, pastas, nomes in os.walk(RAIZ):
        pastas[:] = [p for p in pastas if p not in IGNORAR]
        for n in nomes:
            if n.endswith(ext):
                yield os.path.relpath(os.path.join(raiz, n), RAIZ)


MD = sorted(arquivos(".md"))

# 1. links e imagens -------------------------------------------------------
n_links = 0
for arq in MD:
    texto = ler(arq)
    sem_codigo = re.sub(r"```.*?```", "", texto, flags=re.S)
    for alvo in re.findall(r"\]\(([^)\s]+)", sem_codigo):
        if re.match(r"(https?|mailto):", alvo) or alvo.startswith("#"):
            continue
        caminho = unquote(alvo.split("#")[0])
        destino = os.path.normpath(os.path.join(RAIZ, os.path.dirname(arq), caminho))
        n_links += 1
        if not os.path.exists(destino):
            erros.append("%s: link quebrado -> %s" % (arq, alvo))

# 2 e 3. comandos make -----------------------------------------------------
alvos_make = set(re.findall(r"^([a-zA-Z0-9_-]+):", ler("Makefile"), re.M))
# Alvos que chegam do liga.mk comum (familia de imagens da Liga):
alvos_make |= {"instalar", "atualizar", "restaurar-momento",
               "conferir-momento", "liga-momento-instalado"}
if os.path.exists(os.path.join(RAIZ, "liga.mk")):
    alvos_make |= set(re.findall(r"^([a-zA-Z0-9_-]+):", ler("liga.mk"), re.M))
chamados = set(p for p in os.listdir(os.path.join(RAIZ, "cenarios"))
               if os.path.isdir(os.path.join(RAIZ, "cenarios", p)))
n_make = 0
for arq in MD:
    for alvo, resto in re.findall(r"\bmake ([a-z][a-z0-9_-]*)([^\n`|]*)", ler(arq)):
        if alvo in ("command", "git", "sure", "install"):
            continue
        n_make += 1
        if alvo not in alvos_make:
            erros.append("%s: `make %s` nao existe no Makefile" % (arq, alvo))
        if alvo == "conferir":
            for e in re.findall(r"\be=(\w+)", resto):
                if e not in {str(n) for n in range(0, 10)} | {"N"}:
                    erros.append("%s: `make conferir e=%s`: a trilha vai de 0 a 9" % (arq, e))
            for c in re.findall(r"\bc=([\w]+)", resto):
                if c != "0" and c not in chamados:
                    erros.append("%s: `make conferir c=%s`: chamado inexistente" % (arq, c))

# 4. etapas da trilha ------------------------------------------------------
for n in range(1, 10):
    achadas = [p for p in os.listdir(os.path.join(RAIZ, "trilha"))
               if p.startswith("%02d_" % n)]
    if not achadas:
        erros.append("trilha: falta a pasta da etapa %02d" % n)
        continue
    if not os.path.isfile(os.path.join(RAIZ, "trilha", achadas[0], "README.md")):
        erros.append("trilha/%s: falta README.md" % achadas[0])

# 5. estrutura dos chamados ------------------------------------------------
for c in sorted(chamados):
    base = os.path.join("cenarios", c)
    try:
        chamado = ler(os.path.join(base, "chamado.md"))
    except OSError:
        erros.append("%s: falta chamado.md" % base)
        continue
    if not chamado.startswith("# ") or not re.search(r"^\*\*De:\*\*", chamado, re.M):
        erros.append("%s/chamado.md: falta '# Titulo' ou '**De:**'" % base)
    for arq in ("dica1.md", "dica2.md", "dica3.md", "modelo.sql", "conferir.sql"):
        if not os.path.exists(os.path.join(RAIZ, base, arq)):
            erros.append("%s: falta %s" % (base, arq))

# 6. artefatos de gabarito -------------------------------------------------
for rel in ("revisao.md", "retentativas.json", "promover.sh", "ci.yml", "slo.sql",
            "runbook.md", "tests/sem_pedido_no_futuro.sql", "tests/frescor_gold.sql"):
    if not os.path.exists(os.path.join(RAIZ, "gabarito", rel)):
        erros.append("gabarito: falta %s" % rel)

print("links: %d   comandos make: %d   chamados: %d" % (n_links, n_make, len(chamados)))
if erros:
    for e in erros:
        print("%s❌%s %s" % (R, F, e))
    print("%s%d problema(s).%s" % (R, len(erros), F))
    sys.exit(1)
print("%s✅ Documentacao e estrutura consistentes.%s" % (V, F))
