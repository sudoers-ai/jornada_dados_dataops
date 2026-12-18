# 🚨 Os chamados do dia a dia: como são feitos

> ⬅️ [README principal](../README.md)

Para quem mantém o repositório. O aluno usa só os comandos do README.

## Um chamado é uma pasta

| Arquivo | O que é |
|---|---|
| `chamado.md` | o pedido: `# Título`, `**De:** quem pediu`, o que é "resolvido" e o passo a passo |
| `dica1.md` a `dica3.md` | onde olhar, o que está errado, como resolver |
| `modelo.sql` | a **peça nova**, com o defeito. O `make cenario` a copia para `dbt_project/models/marts/cenario_<c>.sql`, o modelo que o aluno corrige |
| `conferir.sql` | devolve linhas `(ok, texto)`, comparando o modelo com uma referência tirada da origem |

O motor fica em `liga/cenarios.py`; o estado do aluno, em `.cenarios.json` e nos
arquivos `cenario_*.sql`, os dois fora do Git.

## Como a conferência funciona

Ao conferir, o motor primeiro roda o **dbt** no modelo novo:

1. se a origem (schema `loja`) mudou, reprova (o guarda);
2. se o dbt **não constrói** o modelo, o chamado continua aberto (a "carga"
   ainda falha) — é o caso do `j1`;
3. se o dbt constrói, o `conferir.sql` diz se os números batem com a origem.

É isso que dá o vermelho antes do verde: o modelo entra com defeito e só passa
depois de corrigido.

## As regras

* **Nenhum atalho resolve.** O defeito fica numa peça nova (o modelo
  `cenario_<c>`), que nem o `make gabarito` nem o `make carregar` consertam.
* **Só vale com o chamado aberto:** sem o `make cenario`, o `make conferir c=` reprova.
* **A última linha diz o que falta**, em português: é ela que a Jornada mostra.
* **O repositório não sabe de moedas.** O relógio e as moedas são da Jornada.
* **Sem solução aqui:** o repositório é público. As soluções ficam num lugar privado.

## Os nove chamados

Três por nível, no mesmo motor (um modelo do dbt com defeito).

**🟢 Júnior** — um ajuste pontual.

| | O chamado | O defeito |
|---|---|---|
| `j1` | a carga falhou, e ninguém foi avisado | soma `valor_total`, coluna que não existe: o dbt não constrói |
| `j2` | o ticket médio por estado está estranho | o join com itens multiplica, e o `count(*)` conta itens, não pedidos |
| `j3` | pedidos entregues por estado não batem | falta o filtro `status = 'entregue'` |

**🟡 Pleno** — pede reestruturar a consulta.

| | O chamado | O defeito |
|---|---|---|
| `p1` | o deploy de sexta quebrou a carga noturna | agrupa por `categoria` sem juntar `stg_produtos`: não constrói |
| `p2` | o painel zerou os cancelamentos | um `where status = 'entregue'` zera o `filter` dos cancelados |
| `p3` | a média móvel da receita não bate | a janela pega 7 dias anteriores e deixa o dia atual de fora |

**🔴 Sênior** — janela, ponto no tempo e bordas.

| | O chamado | O defeito |
|---|---|---|
| `s1` | quantos clientes já eram recorrentes a cada dia? | conta o total do mês e repete em todo dia (falta o ponto no tempo) |
| `s2` | o monitor de volume está contando errado | janela por dia do calendário no lugar das 24h deslizantes |
| `s3` | refaça só os três dias que vieram errados | `between` por data-hora derruba o último dia do período |

## Testar

```bash
make testar-cenarios            # abre, reprova, pede as 3 dicas e desfaz cada chamado
make testar-cenarios s=PASTA    # e aplica PASTA/<c>.sql e confere que passa (e que a errada reprova)
```
