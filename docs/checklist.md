# ✅ Checklist do aluno

> ⬅️ [README principal](../README.md)

Marque cada item **só depois de ver a evidência**. `make status` mostra onde você parou;
`make conferir e=N` confere a etapa `N`.

### 0) Ambiente
* [ ] **Windows:** segui o [guia do Windows](./windows.md) e estou no terminal do Ubuntu
* [ ] `make verificar` terminou com **Tudo certo**
* [ ] `make subir` terminou com **Tudo no ar**
* [ ] `make conferir e=0`: **Etapa 0 conferida**

### 1) Git e revisão
* [ ] Estou num ramo de trabalho e preenchi `revisao/revisao.md`
* [ ] `make conferir e=1`

### 2) Testes de dados
* [ ] Escrevi dois testes em `dbt_project/tests/` e fiz o "experimente errar"
* [ ] `make conferir e=2`

### 3) CI/CD
* [ ] Tenho `ci/promover.sh` e `.github/workflows/ci.yml`
* [ ] `make conferir e=3`

### 4) A DAG
* [ ] Rodei `make dag d=2026-08-30` e a gold tem os 30 dias
* [ ] `make conferir e=4`

### 5) Retentativas
* [ ] Escrevi `config/retentativas.json` (retries ≥ 2, espera crescente)
* [ ] `make conferir e=5`

### 6) Backfill
* [ ] Rodei o backfill de agosto e o total bate com a origem
* [ ] `make conferir e=6`

### 7) Observabilidade
* [ ] O Grafana e o Prometheus mostram a carga; o alerta está carregado
* [ ] `make conferir e=7`

### 8) Frescor e SLO
* [ ] Escrevi `ops/slo.sql` e a carga gravou o frescor
* [ ] `make conferir e=8`

### 9) O incidente
* [ ] Escrevi `docs/runbook.md`, provoquei o incidente e recuperei
* [ ] `make conferir e=9`

### Chamados
* [ ] `make conferir c=j1`, `c=j2` e `c=j3`: resolvidos
