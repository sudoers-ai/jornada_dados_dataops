# -*- coding: utf-8 -*-
"""Funcoes Python usadas pela DAG da carga noturna."""
import os
import datetime as dt

import psycopg2


def _con():
    return psycopg2.connect(
        host=os.getenv("PGHOST", "postgres"), port=os.getenv("PGPORT", "5432"),
        dbname=os.getenv("PGDATABASE", "liga"), user=os.getenv("PGUSER", "sudoers"),
        password=os.getenv("PGPASSWORD", "password"))


def _schema():
    return os.getenv("AMBIENTE", "prod")


def registrar_extracao(**contexto):
    """Marca que a origem chegou para o dia da execucao (o 'ds' do Airflow)."""
    ds = contexto["ds"]
    con = _con(); con.autocommit = True
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS ops.extracoes "
                "(dia date PRIMARY KEY, chegou_em timestamp NOT NULL)")
    cur.execute("INSERT INTO ops.extracoes (dia, chegou_em) VALUES (%s, now()) "
                "ON CONFLICT (dia) DO UPDATE SET chegou_em = now()", (ds,))
    con.close()
    print("extracao registrada para %s" % ds)


def checar_frescor(**contexto):
    """Grava o frescor da gold (quando foi atualizada e quantas linhas tem)."""
    ds = contexto["ds"]
    schema = _schema()
    con = _con(); con.autocommit = True
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS ops.frescor "
                "(dia date PRIMARY KEY, atualizado_em timestamp NOT NULL, linhas_gold integer NOT NULL)")
    cur.execute("SELECT count(*) FROM %s.fct_pedidos_dia" % schema)
    linhas = cur.fetchone()[0]
    cur.execute("INSERT INTO ops.frescor (dia, atualizado_em, linhas_gold) VALUES (%s, now(), %s) "
                "ON CONFLICT (dia) DO UPDATE SET atualizado_em = now(), linhas_gold = EXCLUDED.linhas_gold",
                (ds, linhas))
    con.close()
    print("frescor gravado: %s linhas na gold %s.fct_pedidos_dia" % (linhas, schema))
