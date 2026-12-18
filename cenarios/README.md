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

## Testar

```bash
make testar-cenarios            # abre, reprova, pede as 3 dicas e desfaz cada chamado
make testar-cenarios s=PASTA    # e aplica PASTA/<c>.sql e confere que passa (e que a errada reprova)
```
