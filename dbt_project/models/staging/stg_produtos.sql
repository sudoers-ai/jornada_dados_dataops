select
    id,
    nome,
    categoria,
    preco
from {{ source('loja', 'produtos') }}
