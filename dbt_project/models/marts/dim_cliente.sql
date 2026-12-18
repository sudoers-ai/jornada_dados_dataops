select
    id as id_cliente,
    nome,
    uf
from {{ ref('stg_clientes') }}
