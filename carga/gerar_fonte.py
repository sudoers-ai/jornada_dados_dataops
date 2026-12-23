# -*- coding: utf-8 -*-
"""
Carrega a origem transacional da Liga (schema loja) a partir do MOMENTO
v1-padrao-2026-09: o mes de AGOSTO/2026 do universo canonico da Liga (semente
42, md5 c3dfeabc). Os arquivos em carga/fonte/ sao a projecao desse mes
(clientes, produtos, pedidos e itens) e nao mudam de uma maquina para outra.

Em cima do momento roda a extensao do pipeline (carga/extensao_dataops.py),
que planta o STATUS de cada pedido (o momento nao tem essa coluna). A extensao
so acrescenta: nunca altera uma linha do momento.

Roda dentro do container do Airflow:

    python carga/gerar_fonte.py

Volume (fixo, agosto/2026):
    loja.clientes   500   (todas as pessoas da Liga: SP, RJ, MG)
    loja.produtos   200
    loja.pedidos    865   (os pedidos de 01/08/2026 a 31/08/2026)
    loja.itens    2.622
"""
import os
import sys

import psycopg2

import extensao_dataops

MOMENTO = "v1-padrao-2026-09"
BASE = os.path.dirname(os.path.abspath(__file__))
FONTE = os.path.join(BASE, "fonte")

CFG = dict(host=os.getenv("PGHOST", "postgres"), port=os.getenv("PGPORT", "5432"),
           dbname="liga", user=os.getenv("PGUSER", "sudoers"),
           password=os.getenv("PGPASSWORD", "password"))


def _copiar(cur, tabela, colunas, arquivo):
    caminho = os.path.join(FONTE, arquivo)
    with open(caminho, encoding="utf-8") as fh:
        cur.copy_expert(
            "COPY %s (%s) FROM STDIN WITH (FORMAT csv, HEADER true)" % (tabela, colunas),
            fh)


def carregada(cur):
    """A carga e uma transacao so, e o momento e a ultima linha que ela grava."""
    cur.execute("SELECT to_regclass('loja.itens') IS NOT NULL AND to_regclass('loja.pedidos') IS NOT NULL "
                "AND to_regclass('loja.clientes') IS NOT NULL AND to_regclass('loja.produtos') IS NOT NULL "
                "AND to_regclass('ops.momento') IS NOT NULL")
    if not cur.fetchone()[0]:
        return False
    cur.execute("SELECT EXISTS (SELECT 1 FROM ops.momento)")
    return cur.fetchone()[0]


def main(se_preciso=False):
    con = psycopg2.connect(**CFG)
    cur = con.cursor()

    if se_preciso and carregada(cur):
        con.close()
        print("a origem ja esta no banco: tudo continua como voce deixou (para recarregar: make carregar)")
        return

    # TRUNCATE, e nao DROP ... CASCADE: as views do dbt (stg_*) e as do aluno
    # leem estas tabelas e sobrevivem a recarga
    cur.execute("""
        CREATE SCHEMA IF NOT EXISTS loja;
        CREATE SCHEMA IF NOT EXISTS ops;
        CREATE TABLE IF NOT EXISTS loja.clientes (
            id integer PRIMARY KEY, nome text NOT NULL, uf text NOT NULL,
            criado_em timestamp NOT NULL);
        CREATE TABLE IF NOT EXISTS loja.produtos (
            id integer PRIMARY KEY, nome text NOT NULL, categoria text NOT NULL,
            preco numeric(10,2) NOT NULL);
        CREATE TABLE IF NOT EXISTS loja.pedidos (
            id integer PRIMARY KEY, id_cliente integer NOT NULL REFERENCES loja.clientes(id),
            status text, criado_em timestamp NOT NULL);
        CREATE TABLE IF NOT EXISTS loja.itens (
            id integer PRIMARY KEY, id_pedido integer NOT NULL REFERENCES loja.pedidos(id),
            id_produto integer NOT NULL REFERENCES loja.produtos(id),
            quantidade integer NOT NULL, preco_unitario numeric(10,2) NOT NULL);
        TRUNCATE loja.itens, loja.pedidos, loja.clientes, loja.produtos;
        ALTER TABLE loja.pedidos ALTER COLUMN status DROP NOT NULL;
    """)

    _copiar(cur, "loja.clientes", "id, nome, uf, criado_em", "clientes.csv")
    _copiar(cur, "loja.produtos", "id, nome, categoria, preco", "produtos.csv")
    _copiar(cur, "loja.pedidos", "id, id_cliente, criado_em", "pedidos.csv")
    _copiar(cur, "loja.itens", "id, id_pedido, id_produto, quantidade, preco_unitario", "itens.csv")

    # extensao do pipeline: planta o status de cada pedido (nao vem do momento)
    extensao_dataops.plantar_status(cur)
    cur.execute("ALTER TABLE loja.pedidos ALTER COLUMN status SET NOT NULL")

    # registra o momento carregado (para conferir-momento e o aviso do conferir)
    cur.execute("CREATE TABLE IF NOT EXISTS ops.momento "
                "(momento text PRIMARY KEY, carregado_em timestamp NOT NULL DEFAULT now())")
    cur.execute("DELETE FROM ops.momento")
    cur.execute("INSERT INTO ops.momento (momento) VALUES (%s)", (MOMENTO,))

    cur.execute("SELECT count(*) FROM loja.pedidos")
    n_ped = cur.fetchone()[0]
    cur.execute("SELECT count(*) FROM loja.itens")
    n_item = cur.fetchone()[0]
    con.commit()
    con.close()
    print("loja carregada do momento %s: 500 clientes, 200 produtos, %d pedidos, %d itens"
          % (MOMENTO, n_ped, n_item))


if __name__ == "__main__":
    main(se_preciso="--se-preciso" in sys.argv)
