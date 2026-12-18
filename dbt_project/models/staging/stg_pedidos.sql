select
    id,
    id_cliente,
    status,
    criado_em,
    criado_em::date as dia
from {{ source('loja', 'pedidos') }}
