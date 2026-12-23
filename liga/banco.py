# -*- coding: utf-8 -*-
"""Conexao com o Postgres da Liga e cores do terminal."""
import os
import subprocess

import psycopg2

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V, A, R, C, N, F = "\033[92m", "\033[93m", "\033[91m", "\033[90m", "\033[1m", "\033[0m"

_CFG = dict(host=os.getenv("PGHOST", "postgres"), port=os.getenv("PGPORT", "5432"),
            dbname=os.getenv("PGDATABASE", "liga"), user=os.getenv("PGUSER", "sudoers"),
            password=os.getenv("PGPASSWORD", "password"))


def conexao(dbname=None):
    cfg = dict(_CFG)
    if dbname:
        cfg["dbname"] = dbname
    con = psycopg2.connect(**cfg)
    con.autocommit = True
    return con


def valor(consulta, dbname=None):
    con = conexao(dbname)
    try:
        cur = con.cursor()
        cur.execute(consulta)
        linha = cur.fetchone()
        return linha[0] if linha else None
    finally:
        con.close()


def ambiente():
    return os.getenv("AMBIENTE", "prod")


def git(*args):
    """git no repositorio, como o dono dos arquivos. Se o container estiver
    como root, o git recusaria o repositorio do aluno e, se aceitasse,
    deixaria arquivos do .git com dono root. Devolve (codigo, saida)."""
    dono = os.stat(RAIZ)
    # so o root troca de usuario; sem ser root, o container ja roda como o dono
    como_dono = dict(user=dono.st_uid, group=dono.st_gid) if os.getuid() == 0 else {}
    p = subprocess.run(["git", "-C", RAIZ] + list(args), **como_dono,
                       env=dict(os.environ, HOME="/tmp"), text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    return p.returncode, p.stdout.strip()


def rodar(comando, timeout=600):
    """Roda um comando no shell. Devolve (codigo, saida)."""
    p = subprocess.run(comando, shell=True, cwd=RAIZ, text=True,
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    return p.returncode, p.stdout
