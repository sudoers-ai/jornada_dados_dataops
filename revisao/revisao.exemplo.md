# Revisão da mudança: a carga noturna

> Ninguém mexe na carga sem outra pessoa (ou você mesmo, com método) revisar.
> Esta é a lista que vale como "revisado". Copie este arquivo para
> revisao/revisao.md e marque cada item com [x] só depois de olhar.

- [ ] A mudança está num ramo próprio, não no main (`git switch -c aula/carga-noturna`)
- [ ] Entendi o que a carga faz: origem (loja) → staging → marts → testes → frescor
- [ ] Rodei a carga de um dia e ela terminou verde (`make dag d=2026-08-30`)
- [ ] Os modelos têm testes de dados, e os testes passam (`make conferir e=2`)
- [ ] Nenhum segredo (senha, chave) foi escrito no código ou no commit
- [ ] O diff é pequeno e faz uma coisa só
