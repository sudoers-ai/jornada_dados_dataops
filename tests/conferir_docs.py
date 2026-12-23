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
  e nenhum .md traz pronto o comando do dbt que a etapa 3 pede para montar.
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

# a etapa 3 pede que o aluno monte o comando do dbt: nenhum .md o traz pronto
for arq in MD:
    for n, linha in enumerate(ler(arq).splitlines(), 1):
        if re.search(r"""\bdbt["']?\s+build\b[^`]*\s--\w""", linha):
            erros.append("%s:%d: comando do dbt pronto para colar passa a etapa 3" % (arq, n))

# o clone que o roteiro manda fazer: endereco de verdade, dentro de ~/jornada
for arq in MD:
    texto = ler(arq)
    if re.search(r"git clone\s+<", texto):
        erros.append("%s: git clone com endereco generico" % arq)
    if "git clone" in texto and "cd ~/jornada\n" not in texto:
        erros.append("%s: o git clone tem que ser feito em ~/jornada" % arq)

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

# a resposta da trilha nao fica no repositorio publico: nem alvo make, nem
# arquivo, nem a oferta dela nos textos
_ALVO = "gabarito"
if re.search(r"^%s[\w-]*:" % _ALVO, open(os.path.join(RAIZ, "Makefile"), encoding="utf-8").read(), re.M):
    erros.append("Makefile: o alvo %s* nao volta ao repositorio publico" % _ALVO)
for _pasta, _subs, _nomes in os.walk(RAIZ):
    _subs[:] = [s for s in _subs if s not in (".git", "__pycache__", "saida", "trabalho",
                                              "chamados", "dados", "carga", "tests")]
    for _n in _nomes:
        _rel = os.path.relpath(os.path.join(_pasta, _n), RAIZ).replace(os.sep, "/")
        if _rel.startswith(_ALVO + "/") or _n.startswith(_ALVO):
            erros.append("%s: a resposta da trilha nao fica no repositorio publico" % _rel)
        elif _n.endswith((".md", ".py", ".sh", ".txt", ".ipynb")):
            with open(os.path.join(_pasta, _n), encoding="utf-8", errors="ignore") as _fh:
                if "make " + _ALVO in _fh.read():
                    erros.append("%s: oferece make %s" % (_rel, _ALVO))

# a secao de ajuda que o «Travou?» manda ler tem de existir no curso
_titulos, _citadas = set(), []
for _pasta, _subs, _nomes in os.walk(RAIZ):
    _subs[:] = [s for s in _subs if s not in (".git", "__pycache__", "saida", "trabalho",
                                              "chamados", "dados", "tests")]
    for _n in _nomes:
        if not _n.endswith((".md", ".py")):
            continue
        with open(os.path.join(_pasta, _n), encoding="utf-8", errors="ignore") as _fh:
            _txt = _fh.read()
        if _n.endswith(".md"):
            _titulos |= {re.sub(r"^#{1,6}\s+\W*", "", l).strip()
                         for l in _txt.splitlines() if re.match(r"#{1,6}\s", l)}
        _citadas += [(os.path.relpath(os.path.join(_pasta, _n), RAIZ), c)
                     for c in re.findall(r"Leia o «([^»]+)» d[oa] ", _txt)]
for _arq, _nome in _citadas:
    if _nome not in _titulos:
        erros.append("%s: manda ler «%s», que nao e titulo de secao do curso" % (_arq, _nome))

print("links: %d   comandos make: %d   chamados: %d" % (n_links, n_make, len(chamados)))
if erros:
    for e in erros:
        print("%s❌%s %s" % (R, F, e))
    print("%s%d problema(s).%s" % (R, len(erros), F))
    sys.exit(1)
print("%s✅ Documentacao e estrutura consistentes.%s" % (V, F))
