# -*- coding: utf-8 -*-
"""
Os chamados do dia a dia: um problema de verdade, criado no seu ambiente.

    make cenario c=j1     abre o chamado j1 (cria o problema e mostra o pedido)
    make dica c=j1        a proxima dica (sao 3: onde olhar, o que esta errado, como resolver)
    make conferir c=j1    resolveu? sem estragar o resto?
    make cenarios         os chamados: abertos, resolvidos e as dicas vistas
    make cenario c=0      desfaz os chamados abertos (os seus arquivos ficam)

Cada chamado e uma pasta em cenarios/<c>/:

    chamado.md            o pedido: "# Titulo" e "**De:** quem pediu"
    dica1.md a dica3.md   as dicas
    modelo.sql            a peca NOVA, com o defeito: vira
                          dbt_project/models/marts/cenario_<c>.sql, o modelo
                          que o aluno corrige
    conferir.sql          devolve linhas (ok, texto): o que precisa estar certo,
                          comparando o modelo com uma referencia tirada da origem

Ao conferir, o motor primeiro roda o dbt no modelo novo: se ele quebra, o
chamado continua em aberto (a "carga" ainda falha). Se o dbt passa, o
conferir.sql diz se os numeros batem.

O repositorio nao sabe de tokens: o relogio e os tokens de conhecimento sao do app (Jornada).
O estado fica em .cenarios.json (fora do git).
"""
import datetime
import json
import os
import re
import shutil
import sys

from liga.banco import RAIZ, V, A, R, C, N, F, conexao, rodar

PASTA = os.path.join(RAIZ, "cenarios")
MODELOS = os.path.join(RAIZ, "dbt_project", "models", "marts")
PROJETO = os.path.join(RAIZ, "dbt_project")
DBT = "/opt/dbt-venv/bin/dbt"
ESTADO = os.path.join(RAIZ, ".cenarios.json")
ORDEM = ["j1", "j2", "j3", "p1", "p2", "p3", "s1", "s2", "s3"]
NIVEIS = [("j", "🟢 Júnior"), ("p", "🟡 Pleno"), ("s", "🔴 Sênior")]
DICAS = 3


def existentes():
    return [c for c in ORDEM if os.path.isfile(os.path.join(PASTA, c, "chamado.md"))]


def ler(c, nome):
    with open(os.path.join(PASTA, c, nome), encoding="utf-8") as f:
        return f.read()


def titulo(c):
    return next((l[2:].strip() for l in ler(c, "chamado.md").splitlines() if l.startswith("# ")), c)


def modelo_do_aluno(c):
    return os.path.join(MODELOS, "cenario_%s.sql" % c)


def tabela(c):
    schema = os.getenv("AMBIENTE", "prod")
    return "%s.cenario_%s" % (schema, c)


def para_terminal(md):
    linhas = []
    for l in md.strip().splitlines():
        if re.match(r"^\s*<!--.*-->\s*$", l):  # marcador HTML (ex.: dos videos): so o GitHub mostra
            continue
        if l.startswith("# "):
            l = N + l[2:].strip() + F
        elif l.startswith("## "):
            l = N + l[3:].strip() + F
        elif l.startswith(">"):
            l = C + "│" + F + l[1:]
        l = re.sub(r"\*\*(.+?)\*\*", N + r"\1" + F, l)
        l = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", l)
        linhas.append("  " + l.replace(chr(96), ""))
    return "\n".join(linhas)


def estado():
    try:
        with open(ESTADO, encoding="utf-8") as f:
            e = json.load(f)
    except (OSError, ValueError):
        e = {}
    for k in ("abertos", "resolvidos", "dicas"):
        e.setdefault(k, {})
    return e


def gravar(e):
    with open(ESTADO, "w", encoding="utf-8") as f:
        json.dump(e, f, ensure_ascii=False, indent=2)
        f.write("\n")


def agora():
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def desconhecido(c):
    print("%s❌ Chamado desconhecido: %s.%s Os que existem: %s" % (R, c, F, ", ".join(existentes()) or "nenhum"))
    return 1


def dbt_build(c):
    return rodar("cd %s && %s build --select cenario_%s --profiles-dir %s 2>&1"
                 % (PROJETO, DBT, c, PROJETO), timeout=600)


def dropar(c):
    con = conexao()
    try:
        con.cursor().execute("DROP TABLE IF EXISTS %s CASCADE" % tabela(c))
    except Exception:                              # noqa: BLE001
        pass
    finally:
        con.close()


def guarda():
    """A origem (schema loja) nao pode mudar: o chamado se resolve no modelo."""
    falhas = []
    esperado = {"loja.pedidos": 865, "loja.clientes": 500, "loja.produtos": 200}
    con = conexao()
    try:
        cur = con.cursor()
        for t, n in esperado.items():
            cur.execute("SELECT count(*) FROM %s" % t)
            real = cur.fetchone()[0]
            if real != n:
                falhas.append("%s tem %s linhas, e a origem carregada tem %s "
                              "(para voltar: make carregar)" % (t, real, n))
    finally:
        con.close()
    return falhas


def checar(c):
    con = conexao()
    try:
        cur = con.cursor()
        cur.execute(ler(c, "conferir.sql"))
        return [(bool(ok), str(texto)) for ok, texto in cur.fetchall()]
    finally:
        con.close()


def abrir(c):
    e = estado()
    if c == "0":
        if not e["abertos"]:
            print("  Nenhum chamado aberto. Para ver todos: make cenarios")
            return 0
        for x in list(e["abertos"]):
            alvo = modelo_do_aluno(x)
            if os.path.isfile(alvo):
                os.remove(alvo)
            dropar(x)
        print("%s✅ Desfeito(s): %s.%s A origem e o seu trabalho da trilha continuam lá."
              % (V, ", ".join(e["abertos"]), F))
        e["abertos"] = {}
        gravar(e)
        return 0
    if c not in existentes():
        return desconhecido(c)

    os.makedirs(MODELOS, exist_ok=True)
    destino = modelo_do_aluno(c)
    original = ler(c, "modelo.sql")
    if os.path.isfile(destino):
        with open(destino, encoding="utf-8") as f:
            if f.read() != original:
                shutil.copyfile(destino, destino.replace(".sql", ".anterior.sql"))
    with open(destino, "w", encoding="utf-8") as f:
        f.write(original)

    e["abertos"][c] = agora()
    e["resolvidos"].pop(c, None)
    gravar(e)
    print()
    print(para_terminal(ler(c, "chamado.md")))
    print()
    print("  %s📂 O seu modelo:%s dbt_project/models/marts/cenario_%s.sql" % (N, F, c))
    print("  %s✅ Conferir:%s    make conferir c=%s" % (N, F, c))
    print("  %s💡 Travou?%s      make dica c=%s" % (N, F, c))
    print()
    print("%s✅ Chamado %s aberto.%s" % (V, c, F))
    return 0


def dica(c):
    if c not in existentes():
        return desconhecido(c)
    e = estado()
    if c not in e["abertos"] and c not in e["resolvidos"]:
        print("%s❌ Abra o chamado primeiro:%s make cenario c=%s" % (R, F, c))
        return 1
    vistas = int(e["dicas"].get(c) or 0)
    if vistas >= DICAS:
        print("  Você já viu as %d dicas. Aqui estão de novo:\n" % DICAS)
        for n in range(1, DICAS + 1):
            print(para_terminal(ler(c, "dica%d.md" % n)) + "\n")
        return 0
    n = vistas + 1
    print()
    print(para_terminal(ler(c, "dica%d.md" % n)))
    print()
    e["dicas"][c] = n
    gravar(e)
    resto = DICAS - n
    print("  %s(dica %d de %d%s)%s" % (C, n, DICAS, "; a próxima: make dica c=%s" % c if resto else "", F))
    return 0


def listar():
    e = estado()
    tem = existentes()
    print()
    print("  %sChamados do dia a dia%s  %s(abra um com: make cenario c=j1)%s" % (N, F, C, F))
    for letra, nome in NIVEIS:
        deste = [c for c in tem if c[0] == letra]
        print()
        if not deste:
            print("  %s  %s(ainda não chegaram)%s" % (nome, C, F))
            continue
        print("  " + nome)
        for c in deste:
            if c in e["resolvidos"]:
                situacao = V + "✅ resolvido" + F
            elif c in e["abertos"]:
                situacao = A + "⏳ aberto" + F
            else:
                situacao = C + "—" + F
            d = int(e["dicas"].get(c) or 0)
            dicas = (" · %d dica%s" % (d, "s" if d > 1 else "")) if d else ""
            print("    %s  %-58s %s%s" % (c, titulo(c)[:58], situacao, dicas))
    print()
    return 0


def conferir(c):
    if c not in existentes():
        return desconhecido(c)
    e = estado()
    if c not in e["abertos"]:
        print("%s❌ O chamado %s não está aberto. Abra com: make cenario c=%s%s" % (R, c, c, F))
        return 1
    falhas = guarda()
    if falhas:
        for t in falhas:
            print("  %s❌%s %s" % (R, F, t))
        print("%s❌ A origem mudou: o chamado se resolve no modelo, sem mexer no schema loja.%s" % (R, F))
        return 1
    cod, saida = dbt_build(c)
    if cod != 0:
        fim = [l for l in saida.strip().splitlines() if l.strip()][-6:]
        for l in fim:
            print("  %s%s%s" % (C, l, F))
        print("%s❌ A carga ainda falha: o dbt não consegue construir o modelo cenario_%s.%s" % (R, c, F))
        return 1
    try:
        linhas = checar(c)
    except Exception as erro:                      # noqa: BLE001
        print("  %s%s%s" % (C, str(erro).strip().splitlines()[0][:200], F))
        print("%s❌ Não consegui ler o modelo: ele precisa ter as colunas do conferir.sql.%s" % (R, F))
        return 1
    print()
    print("  %s%s%s — %s" % (N, c, F, titulo(c)))
    for ok, t in linhas:
        print("  %s %s" % (V + "✅" + F if ok else R + "❌" + F, t))
    print()
    ruins = [t for ok, t in linhas if not ok]
    if ruins:
        print("%s❌ Ainda não: %s%s" % (R, ruins[0], F))
        return 1
    e["resolvidos"][c] = agora()
    gravar(e)
    print("%s✅ Chamado %s resolvido.%s" % (V, c, F))
    return 0


def main(args):
    cmd, c = (args + ["", ""])[:2]
    c = c.strip().lower()
    if cmd == "abrir" and c:
        return abrir(c)
    if cmd == "dica" and c:
        return dica(c)
    if cmd == "conferir" and c:
        return conferir(c)
    if cmd == "listar":
        return listar()
    print("uso: python -m liga.cenarios abrir|dica|conferir <c> | listar")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
