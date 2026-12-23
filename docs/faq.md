# ❓ FAQ

> ⬅️ [README principal](../README.md)

**O Airflow demora a subir.** Normal: na primeira vez ele prepara o banco de metadados e
pode levar 1 a 2 minutos. `make status` mostra quando fica pronto.

**`make conferir` diz que o serviço não está no ar.** Rode `make status`. Se um serviço
estiver vermelho, `make logs s=<serviço>` mostra o motivo. Memória de menos é a causa mais
comum — feche o que não estiver usando.

**A carga falhou numa tarefa dbt.** Abra o Airflow (http://localhost:9640), clique na
tarefa vermelha e veja o log. Quase sempre é um modelo com erro de SQL.

**Quero recomeçar do zero.** `make limpar` apaga o banco; `make subir` recria tudo com a
mesma origem.

**`Permission denied` ao salvar um arquivo do curso.** Uma versão antiga criava como root o
modelo do chamado. Atualize o curso (`git pull`) e rode `make subir`: os arquivos voltam a
ser seus, sem `sudo`. Se continuar, na pasta do curso:
`sudo chown -R "$(id -u):$(id -g)" .`

**Porta ocupada.** Troque a porta no `.env` (criado a partir do `.env.example`) e
`make subir` de novo.

**Os números são sempre os mesmos?** Sim. A origem tem semente fixa e datas fixas (agosto
de 2026), então a conferência é igual em qualquer máquina.
