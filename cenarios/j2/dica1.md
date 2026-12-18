**Dica 1: onde olhar.** Compare o número de **pedidos** que o seu modelo conta
por UF com o total real. `select count(*) from loja.pedidos p join loja.clientes
c on c.id=p.id_cliente where c.uf='SP';` Agora veja o que o seu modelo devolve
na coluna `pedidos` para SP: está muito maior.