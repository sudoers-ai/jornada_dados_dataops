**Dica 3: como resolver.** Troque `sum(i.valor_total)` por `sum(i.valor)`,
salve e rode `make conferir c=j1`. Depois, confirme que o alerta está ativo:
`observabilidade/alertas.yml` tem o `CargaNoturnaFalhou` — é ele que avisa
quando uma tarefa falha, para ninguém mais ficar no escuro até as 8h.