-- Teste de dados: nenhum pedido pode ter data depois do fim de agosto de 2026
-- (a janela da Liga é fixa). Se este SELECT devolver linhas, o teste falha.
select dia
from {{ ref('stg_pedidos') }}
where dia > '2026-08-31'
