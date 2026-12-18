# -*- coding: utf-8 -*-
"""
Extensao do curso dataops sobre o MOMENTO v1-padrao-2026-09.

O momento nao tem o STATUS do pedido (entregue / em transito / cancelado) -
essa e uma informacao de operacao, propria do pipeline deste curso. Esta
extensao planta o status de forma DETERMINISTICA (a mesma em qualquer maquina),
com semente propria derivada da semente 42 do universo e do nome do curso.

Regra: a extensao SO acrescenta a coluna status; nunca altera clientes,
produtos, pedidos ou itens que vem do momento.
"""
import random

# semente propria, derivada do universo (42) e do curso; string = deterministica
# em qualquer maquina (random.Random converte a string por sha512, sem depender
# do PYTHONHASHSEED).
SEMENTE = "v1-padrao-2026-09:dataops:42"

# distribuicao do status (a mesma proporcao de sempre: 3/5 entregue, 1/5 em
# transito, 1/5 cancelado).
PESOS = ["entregue", "entregue", "entregue", "em_transito", "cancelado"]


def plantar_status(cur):
    """Atribui um status a cada pedido de loja.pedidos, em ordem de id."""
    cur.execute("SELECT id FROM loja.pedidos ORDER BY id")
    ids = [linha[0] for linha in cur.fetchall()]
    rng = random.Random(SEMENTE)
    valores = [(rng.choice(PESOS), pid) for pid in ids]
    cur.executemany("UPDATE loja.pedidos SET status = %s WHERE id = %s", valores)
