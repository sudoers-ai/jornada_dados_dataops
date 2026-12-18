select
    id,
    id_pedido,
    id_produto,
    quantidade,
    preco_unitario,
    (quantidade * preco_unitario)::numeric(12,2) as valor
from {{ source('loja', 'itens') }}
