**Dica 2: o que está errado.** O modelo agrupa por `pr.categoria`, mas nunca
junta `stg_produtos`. Faltou o `join`: por isso o dbt não constrói e a carga
quebra na madrugada. Cada item sabe o seu `id_produto`; a categoria está no
produto.
