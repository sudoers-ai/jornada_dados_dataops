#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""testar-sem-solucao num laboratorio ja usado: as metricas antigas saem antes
da prova, senao a etapa 7 passa sem nada feito. Sem Docker: o `docker` e um
duble que guarda o que foi pedido, numa copia do repositorio."""
import os
import shutil
import subprocess
import sys
import tempfile

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

DOCKER = r"""#!/usr/bin/env bash
echo "$*" >> "$LAB/pedidos"
case "$*" in
  inspect*) echo healthy ;;
  "compose restart statsd") rm -f "$LAB/metrica_statsd" ;;
  "compose run"*" prometheus -c rm -rf /prometheus/*") rm -f "$LAB/metrica_prometheus" ;;
  *"testar_trilha.py --so-reprova")
    [ ! -e "$LAB/metrica_statsd" ] && [ ! -e "$LAB/metrica_prometheus" ] || exit 1 ;;
esac
"""

with tempfile.TemporaryDirectory() as lab:
    curso = os.path.join(lab, "curso")
    shutil.copytree(RAIZ, curso, ignore=shutil.ignore_patterns(".git", ".env", "saida"))
    for nome, conteudo in (("docker", DOCKER), ("metrica_statsd", ""), ("metrica_prometheus", "")):
        with open(os.path.join(lab, nome), "w") as fh:
            fh.write(conteudo)
    os.chmod(os.path.join(lab, "docker"), 0o755)
    env = {k: v for k, v in os.environ.items() if k not in ("MAKEFLAGS", "MFLAGS", "MAKELEVEL")}
    env.update(LAB=lab, PATH=lab + os.pathsep + env["PATH"])
    # MAKE=true: os sub-alvos (subir, dag, testar-docs) nao rodam
    p = subprocess.run(["make", "testar-sem-solucao", "SIM=1", "MAKE=true"], cwd=curso, env=env,
                       text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=120)
    with open(os.path.join(lab, "pedidos")) as fh:
        pedidos = fh.read().splitlines()

assert p.returncode == 0, "a prova repetida falhou com as metricas antigas:\n" + p.stdout
# so as metricas: nenhum volume inteiro, nada do aluno
apagam = [l for l in pedidos if " down" in l or "volume " in l or " rm " in l]
assert apagam == ["compose rm -sfv prometheus",
                  "compose run --rm --no-deps -T --entrypoint sh prometheus -c rm -rf /prometheus/*"], \
    "apagou alem das metricas: %s" % apagam
print("✅ testar-sem-solucao repetido: as metricas antigas saem antes da prova")
