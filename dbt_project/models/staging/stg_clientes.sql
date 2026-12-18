select
    id,
    nome,
    uf,
    criado_em
from {{ source('loja', 'clientes') }}
