# ==========================================================================
# Liga Sudoers - DataOps, CI/CD, Orquestracao e Confiabilidade (DE 12)
#
#   make ajuda      lista tudo
#
# Dois atalhos acompanham a trilha inteira:
#   make status          onde eu parei?  (os servicos e o resumo de cada etapa)
#   make conferir e=N    fiz certo?      (uma etapa, item por item)
# ==========================================================================
.DEFAULT_GOAL := ajuda
SHELL := /bin/bash
DC    := docker compose

$(shell [ -f .env ] || cp .env.example .env 2>/dev/null)
-include .env
export PORTA_POSTGRES

# ---- familia de imagens e momento dos dados (peca comum: liga.mk) ----
# O core dos dados e o MOMENTO v1-padrao-2026-09: o mes de agosto/2026 do
# universo canonico (semente 42, md5 c3dfeabc) e a fonte da origem (schema
# loja); a extensao do pipeline (o status de cada pedido) roda por cima, sem
# alterar o momento. Por isso restaurar-momento recarrega a origem e
# conferir-momento confere as contagens-ancora de agosto.
LIGA_SERVICO_BANCO := postgres
LIGA_VOLUME_BANCO  := pgdata
LIGA_DB_USER       := sudoers
LIGA_DB_NAME       := liga
# o momento instalado: gravado em ops.momento pela carga
LIGA_CMD_MOMENTO   := $(DC) exec -T postgres psql -tAqX -U sudoers -d liga -c "SELECT momento FROM ops.momento LIMIT 1"
# confere as contagens-ancora de agosto na origem (erro => reprova)
LIGA_CMD_CONFERIR  := $(DC) exec -T postgres psql -v ON_ERROR_STOP=1 -tAqX -U sudoers -d liga -c "SELECT 1/(CASE WHEN (SELECT count(*) FROM loja.pedidos)=865 AND (SELECT count(*) FROM loja.clientes)=500 AND (SELECT count(*) FROM loja.produtos)=200 THEN 1 ELSE 0 END)" >/dev/null
include liga.mk

.PHONY: ajuda verificar subir carregar status derruba limpar logs diagnostico \
        conferir dag backfill incidente psql sql cenario dica cenarios \
        testar-trilha testar-cenarios testar-voltar testar-docs testar-sem-solucao testar-com-solucao \
        restaurar-momento donos

ajuda:  ## mostra esta ajuda
	@echo ""
	@echo "  Liga Sudoers - DataOps, CI/CD, Orquestracao e Confiabilidade (DE 12)"
	@echo "  ---------------------------------------------------------------"
	@grep -hE '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) \
	  | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[1m%-16s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "  Etapas do make conferir e=N: 0 ambiente, 1 git e revisao, 2 testes de dados,"
	@echo "  3 CI/CD, 4 a DAG, 5 retentativas, 6 backfill, 7 observabilidade,"
	@echo "  8 frescor e SLO, 9 o incidente"
	@echo "  Chamados do dia a dia (depois da trilha): make cenarios"
	@echo ""

# ---------------------------------------------------------------- ambiente
verificar:   ## confere Docker, portas e memoria ANTES de subir
	@bash scripts/verificar.sh

# o Airflow grava na pasta como voce, e nao como root (antes de qualquer "up")
donos: liga-env
	@bash scripts/donos.sh

subir: .liga.lock liga-aviso donos  ## sobe os servicos e carrega a origem na primeira vez
	$(DC) up -d
	@echo "aguardando o Postgres e o Airflow ficarem prontos (pode levar 1 a 2 min)..."
	@bash scripts/esperar.sh
	@$(DC) exec -T airflow bash carga/carregar.sh --se-preciso
	@echo ""
	@echo "  Tudo no ar."
	@echo "  Airflow:    http://localhost:$${PORTA_AIRFLOW:-9640}   (usuario sudoers / senha password)"
	@echo "  Grafana:    http://localhost:$${PORTA_GRAFANA:-9643}"
	@echo "  Prometheus: http://localhost:$${PORTA_PROMETHEUS:-9642}"
	@echo "  Primeira vez? Continue em trilha/01_git_e_revisao/README.md"
	@echo "  Voltando?     make status mostra onde voce parou"
	@echo ""

carregar:    ## recarrega a origem (schema loja), sempre com os mesmos dados
	@bash scripts/esperar.sh
	@$(DC) exec -T airflow bash carga/carregar.sh

status:      ## onde eu parei? os servicos e o que ja foi feito em cada etapa
	@bash scripts/status.sh

derruba:     ## para os containers (MANTEM os dados e o seu trabalho)
	$(DC) down

limpar:      ## para tudo e APAGA o banco (recomeca do zero)
	@SIM=$(SIM) bash scripts/limpar.sh

logs:        ## segue os logs de um servico (make logs s=airflow)
	@test -n "$(s)" || (echo "uso: make logs s=airflow   (postgres, airflow, statsd, prometheus, grafana)" && exit 1)
	$(DC) logs -f $(s)

diagnostico: ## junta tudo que o instrutor precisa para te ajudar
	@bash scripts/diagnostico.sh

# --------------------------------------------------------------- trabalho
psql:        ## abre o psql no banco liga (saia com \q)
	@docker exec -it dataops_postgres psql -U sudoers -d liga

sql:         ## roda um arquivo .sql no banco liga (make sql f=ops/slo.sql)
	@test -n "$(f)" || (echo "uso: make sql f=ops/slo.sql" && exit 1)
	@$(DC) exec -T airflow psql -v ON_ERROR_STOP=1 -f $(f)

dag:         ## roda a carga noturna para um dia (make dag d=2026-08-30)
	@test -n "$(d)" || (echo "uso: make dag d=2026-08-30" && exit 1)
	@bash scripts/esperar.sh
	@$(DC) exec -T airflow airflow dags test carga_noturna $(d)

backfill:    ## refaz um periodo (make backfill de=2026-08-01 ate=2026-08-31)
	@test -n "$(de)" -a -n "$(ate)" || (echo "uso: make backfill de=2026-08-01 ate=2026-08-31" && exit 1)
	@bash scripts/esperar.sh
	@$(DC) exec -T airflow bash -c 'd="$(de)"; while [[ "$$d" < "$(ate)" || "$$d" == "$(ate)" ]]; do airflow dags test carga_noturna "$$d" || exit 1; d=$$(date -I -d "$$d + 1 day"); done'

incidente:   ## simula um incidente: a gold some (siga docs/runbook.md para voltar)
	@docker exec -i dataops_postgres psql -U sudoers -d liga -c "DROP TABLE IF EXISTS $${AMBIENTE:-prod}.fct_pedidos_dia CASCADE" >/dev/null
	@echo "  Incidente: a gold $${AMBIENTE:-prod}.fct_pedidos_dia sumiu. O painel ficou vazio."
	@echo "  Siga o runbook (docs/runbook.md) para recuperar a carga."

# ---------------------------------------------------------------- provas
conferir:    ## fiz certo? uma etapa (e=4) ou um chamado (c=j1)
	@if [ -n "$(e)" ]; then bash scripts/conferir.sh "$(e)"; \
	 elif [ -n "$(c)" ]; then bash scripts/cenario.sh conferir "$(c)"; \
	 else echo "uso: make conferir e=0  (a etapa) ou  make conferir c=j1  (um chamado)"; exit 1; fi

# ---------------------------------------------------------- chamados do dia a dia
cenario:     ## abre um chamado do dia a dia (make cenario c=j1); c=0 desfaz os abertos
	@test -n "$(c)" || (echo "uso: make cenario c=j1   (c=0 desfaz os abertos; a lista: make cenarios)" && exit 1)
	@bash scripts/cenario.sh abrir "$(c)"

dica:        ## a proxima dica de um chamado (make dica c=j1)
	@test -n "$(c)" || (echo "uso: make dica c=j1" && exit 1)
	@bash scripts/cenario.sh dica "$(c)"

cenarios:    ## os chamados do dia a dia: abertos, resolvidos e as dicas vistas
	@bash scripts/cenario.sh listar

testar-trilha: ## (manutencao) confere a trilha inteira (so via testar-com-solucao)
	@bash scripts/esperar.sh
	@$(DC) exec -T airflow python tests/testar_trilha.py $(args)

testar-cenarios: ## (manutencao) abre, reprova e desfaz cada chamado; s=PASTA testa as solucoes
	@bash scripts/esperar.sh
	@rm -rf saida/solucoes; if [ -n "$(s)" ]; then mkdir -p saida/solucoes && cp -r "$(s)"/*.sql saida/solucoes/ 2>/dev/null || true; fi
	@$(DC) exec -T airflow python tests/testar_cenarios.py $(if $(s),--solucoes saida/solucoes); r=$$?; rm -rf saida/solucoes; exit $$r
	@$(DC) exec -T airflow python tests/testar_donos.py

testar-voltar: ## (manutencao) parar, subir e recarregar nao apagam o que o aluno fez (pede a carga ja rodada)
	@bash scripts/esperar.sh
	@$(DC) exec -T airflow python tests/testar_voltar.py antes
	@# o que uma instalacao antiga deixou como root: o subir tem que devolver
	@$(DC) exec -T -u 0 airflow sh -c 'mkdir -p saida && touch saida/de_uma_versao_antiga'
	@$(MAKE) --no-print-directory derruba
	@$(MAKE) --no-print-directory subir
	@$(DC) exec -T airflow python tests/testar_donos.py
	@rm -f saida/de_uma_versao_antiga
	@$(DC) exec -T airflow python tests/testar_voltar.py depois
	@$(MAKE) --no-print-directory carregar
	@$(DC) exec -T airflow python tests/testar_voltar.py depois
	@$(DC) exec -T airflow python tests/testar_voltar.py apagar

# ------------------------------------------------- provas publicas (sem solucao)
testar-docs: ## (prova) coerencia dos .md e sentinela da familia de imagens
	@python3 tests/conferir_docs.py
	@python3 tests/test_so_reprova.py
	@python3 checar_familia.py .
	@python3 tests/test_erro_dbt.py
	@python3 tests/test_sem_solucao_repetido.py
	@python3 tests/test_ramo_da_prova.py
	@$(MAKE) --no-print-directory conferir-videos

testar-sem-solucao: ## (prova) etapas e chamados reprovam sem nada feito + docs
	@[ "$$CI" = "true" ] || [ "$$SIM" = "1" ] || { \
	  echo ""; \
	  echo "  Este teste apaga o seu trabalho: esvazia os schemas dev, homolog, prod e ops do banco"; \
	  echo "  e remove revisao/revisao.md, config/retentativas.json, ci/promover.sh, .github/workflows/ci.yml,"; \
	  echo "  ops/slo.sql, docs/runbook.md e dbt_project/tests/."; \
	  echo "  Também desfaz os chamados abertos, apaga os seus modelos dos chamados em"; \
	  echo "  dbt_project/models/marts/, zera as métricas do laboratório (statsd e Prometheus)"; \
	  echo "  e roda a carga noturna (make dag d=2026-08-30)."; \
	  echo "  Para rodar mesmo assim: SIM=1 make testar-sem-solucao"; \
	  echo ""; exit 1; }
	@$(MAKE) --no-print-directory subir
	@bash scripts/esperar.sh
	@# metrica de uma rodada anterior faria a etapa 7 passar sem nada feito
	@$(DC) restart statsd
	@$(DC) rm -sfv prometheus
	@$(DC) run --rm --no-deps -T --entrypoint sh prometheus -c 'rm -rf /prometheus/*'
	@$(DC) up -d --wait prometheus
	@$(DC) exec -T airflow python tests/testar_trilha.py --so-reprova
	@$(MAKE) --no-print-directory dag d=2026-08-30
	@$(DC) exec -T airflow python tests/testar_cenarios.py
	@$(DC) exec -T airflow python tests/testar_donos.py
	@$(MAKE) --no-print-directory testar-voltar
	@$(MAKE) --no-print-directory testar-docs

testar-com-solucao: subir ## (prova, repo privado) aplica SOLUCOES=pasta: solucoes aprovam, erradas reprovam
	@test -n "$(SOLUCOES)" || (echo "uso: make testar-com-solucao SOLUCOES=caminho/da/pasta" && exit 1)
	@test -d "$(SOLUCOES)" || { echo "  A pasta das solucoes nao existe: $(SOLUCOES)"; exit 1; }
	@bash scripts/esperar.sh
	@bash scripts/trilha_privada.sh "$(SOLUCOES)" $(DC) exec -T airflow python tests/testar_trilha.py
	@rm -rf saida/solucoes; mkdir -p saida/solucoes; cp -r "$(SOLUCOES)"/*.sql saida/solucoes/ 2>/dev/null || true
	@$(DC) exec -T airflow python tests/testar_cenarios.py --solucoes saida/solucoes; r=$$?; rm -rf saida/solucoes; exit $$r

# ---- restaurar-momento do dataops: recarga GERATIVA da origem (= momento) ----
# Sobrescreve o alvo generico do liga.mk: a origem (schema loja) vem do mes de
# agosto do momento, reproduzido por carga/carregar.sh, e nao de uma imagem.
restaurar-momento:
	@if [ "$(SIM)" != "1" ]; then \
	  echo "  Isto APAGA o banco e recarrega o momento $(MOMENTO)."; \
	  printf "  Para confirmar, digite SIM: "; read r; \
	  [ "$$r" = "SIM" ] || { echo "  Cancelado."; exit 1; }; \
	fi
	@bash scripts/donos.sh
	@$(DC) up -d
	@bash scripts/esperar.sh
	@$(DC) exec -T airflow bash carga/carregar.sh
	@echo "  Momento $(MOMENTO) recarregado (origem do mes de agosto)."
