**Dica 3: como resolver.** Recorte pela **data**, não pela data-hora:
`where p.dia between '2026-08-10' and '2026-08-12'` (a coluna `dia` de
`stg_pedidos` já é `criado_em::date`). Assim o dia 12 entra inteiro. Salve e rode
`make conferir c=s3`.
