# -*- coding: utf-8 -*-
"""
Gera a origem transacional da Liga (schema loja), SEMPRE igual em qualquer
maquina: semente fixa (random.Random(42)) e datas fixas (agosto de 2026).
Nada de Faker nem de "data de hoje": a conferencia tem que ser a mesma para
todos. Roda dentro do container do Airflow:

    python carga/gerar_fonte.py

Volume (fixo):
    loja.clientes   200
    loja.produtos    40
    loja.pedidos  1.830  (61 pedidos/dia x 30 dias: 2026-08-01 a 2026-08-30)
    loja.itens    ~4.500 (1 a 4 itens por pedido)
"""
import os
import random
import datetime as dt

import psycopg2

CFG = dict(host=os.getenv("PGHOST", "postgres"), port=os.getenv("PGPORT", "5432"),
           dbname="liga", user=os.getenv("PGUSER", "sudoers"),
           password=os.getenv("PGPASSWORD", "password"))

INICIO = dt.date(2026, 8, 1)
DIAS = 30
PEDIDOS_POR_DIA = 61
UFS = ["SP", "MG", "RJ"]
STATUS = ["entregue", "entregue", "entregue", "em_transito", "cancelado"]
NOMES = ["Ana", "Bruno", "Carla", "Diego", "Elena", "Felipe", "Gabi", "Hugo",
         "Ines", "Joao", "Karen", "Lucas", "Marina", "Nina", "Otavio", "Paula"]
SOBRE = ["Silva", "Souza", "Costa", "Lima", "Alves", "Rocha", "Dias", "Melo"]
CATS = ["Periferico", "Rede", "Armazenamento", "Energia", "Cabo"]


def main():
    r = random.Random(42)
    con = psycopg2.connect(**CFG)
    con.autocommit = True
    cur = con.cursor()

    cur.execute("""
        DROP TABLE IF EXISTS loja.itens, loja.pedidos, loja.clientes, loja.produtos CASCADE;
        CREATE TABLE loja.clientes (
            id integer PRIMARY KEY, nome text NOT NULL, uf text NOT NULL,
            criado_em timestamp NOT NULL);
        CREATE TABLE loja.produtos (
            id integer PRIMARY KEY, nome text NOT NULL, categoria text NOT NULL,
            preco numeric(10,2) NOT NULL);
        CREATE TABLE loja.pedidos (
            id integer PRIMARY KEY, id_cliente integer NOT NULL REFERENCES loja.clientes(id),
            status text NOT NULL, criado_em timestamp NOT NULL);
        CREATE TABLE loja.itens (
            id integer PRIMARY KEY, id_pedido integer NOT NULL REFERENCES loja.pedidos(id),
            id_produto integer NOT NULL REFERENCES loja.produtos(id),
            quantidade integer NOT NULL, preco_unitario numeric(10,2) NOT NULL);
    """)

    clientes = []
    for i in range(1, 201):
        nome = "%s %s" % (r.choice(NOMES), r.choice(SOBRE))
        uf = r.choice(UFS)
        criado = dt.datetime(2026, 1, 1) + dt.timedelta(days=r.randint(0, 180))
        clientes.append((i, nome, uf, criado))
    cur.executemany("INSERT INTO loja.clientes VALUES (%s,%s,%s,%s)", clientes)

    produtos = []
    for i in range(1, 41):
        preco = round(r.uniform(15, 900), 2)
        produtos.append((i, "Produto %02d" % i, r.choice(CATS), preco))
    cur.executemany("INSERT INTO loja.produtos VALUES (%s,%s,%s,%s)", produtos)

    pedidos, itens = [], []
    pid, iid = 0, 0
    for d in range(DIAS):
        dia = INICIO + dt.timedelta(days=d)
        for _ in range(PEDIDOS_POR_DIA):
            pid += 1
            cliente = r.randint(1, 200)
            hora = dt.datetime(dia.year, dia.month, dia.day,
                               r.randint(0, 23), r.randint(0, 59), r.randint(0, 59))
            pedidos.append((pid, cliente, r.choice(STATUS), hora))
            for _ in range(r.randint(1, 4)):
                iid += 1
                prod = produtos[r.randint(0, 39)]
                itens.append((iid, pid, prod[0], r.randint(1, 3), prod[3]))
    cur.executemany("INSERT INTO loja.pedidos VALUES (%s,%s,%s,%s)", pedidos)
    cur.executemany("INSERT INTO loja.itens VALUES (%s,%s,%s,%s,%s)", itens)

    cur.execute("SELECT count(*) FROM loja.pedidos")
    n_ped = cur.fetchone()[0]
    cur.execute("SELECT count(*) FROM loja.itens")
    n_item = cur.fetchone()[0]
    con.close()
    print("loja carregada: 200 clientes, 40 produtos, %d pedidos, %d itens" % (n_ped, n_item))


if __name__ == "__main__":
    main()
