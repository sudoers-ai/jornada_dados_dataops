**Dica 1: onde olhar.** Rode `make dag d=2026-08-30` e leia o erro da tarefa
`dbt_marts`. O dbt reclama de `pr.categoria`: ele não sabe de onde vem esse
`pr`. A categoria mora em `stg_produtos`, e o modelo só lê `stg_itens`.
