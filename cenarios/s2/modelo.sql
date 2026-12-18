-- cenario_s2: pedidos na janela de 24h encerrada em cada pedido (monitor de volume).
-- Corrija AQUI e rode: make conferir c=s2
select
    p.id,
    count(*) over (partition by p.criado_em::date) as pedidos_24h
from {{ ref('stg_pedidos') }} p
