**Dica 1: onde olhar.** O modelo usa
`count(*) over (partition by p.criado_em::date)`: isso agrupa por **dia do
calendário**, e não por 24 horas corridas. Dois pedidos do mesmo dia se enxergam
mesmo com 20 horas de diferença; dois pedidos a 3 horas de distância, mas em dias
diferentes, não.
