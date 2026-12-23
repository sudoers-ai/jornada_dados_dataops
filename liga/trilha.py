# -*- coding: utf-8 -*-
"""
O passo a passo (a trilha) de DataOps, etapa por etapa.

    make status          onde eu parei? os servicos e o resumo de cada etapa
    make conferir e=N    fiz certo? uma etapa, item por item

Cada etapa confere o ESTADO do ambiente (os arquivos do repositorio, o banco,
as DAGs e as metricas), e nao o que voce digitou. Nenhuma etapa passa so por
subir o ambiente: cada conferencia pede algo que voce fez.

As etapas que contam vao de 1 a 9 (a 0 e so o ambiente). O detalhe de cada
conferencia esta nas funcoes verificar_eN abaixo.
"""
import os
import re
import sys

from liga.banco import RAIZ, V, A, R, C, N, F, valor, ambiente, rodar, git

DBT = "/opt/dbt-venv/bin/dbt"
PROJETO = os.path.join(RAIZ, "dbt_project")

# etapa -> (titulo, pasta do roteiro)
ETAPAS = {
    0: ("Ambiente", None),
    1: ("Git e revisao", "trilha/01_git_e_revisao"),
    2: ("Testes de dados", "trilha/02_testes_de_dados"),
    3: ("CI/CD: promover sem quebrar", "trilha/03_ci_cd"),
    4: ("A DAG da carga noturna", "trilha/04_a_dag"),
    5: ("Agendamento e retentativas", "trilha/05_agendamento_e_retries"),
    6: ("Backfill de 31 dias", "trilha/06_backfill"),
    7: ("Logs, metricas e alertas", "trilha/07_observabilidade"),
    8: ("Frescor e SLO", "trilha/08_frescor_e_slo"),
    9: ("O incidente e o runbook", "trilha/09_o_incidente"),
}

CONTAM = [e for e in ETAPAS if e != 0]


# ------------------------------------------------------------- utilidades
def arquivo(rel):
    return os.path.join(RAIZ, rel)


def existe(rel):
    return os.path.exists(arquivo(rel))


def texto(rel):
    with open(arquivo(rel), encoding="utf-8") as fh:
        return fh.read()


def tabela_existe(nome):
    return bool(valor("SELECT to_regclass('%s') IS NOT NULL" % nome))


def contar(nome):
    return valor("SELECT count(*) FROM %s" % nome)


def item(ok, texto_ok, texto_falta):
    return (bool(ok), texto_ok if ok else texto_falta)


def sem_comentarios(rel, marca):
    """O arquivo sem as linhas de comentario (o modelo cita a resposta nelas)."""
    return "\n".join(l for l in texto(rel).splitlines() if not l.lstrip().startswith(marca))


def comandos(rel):
    """Sem os comentarios e com a linha quebrada por barra invertida emendada."""
    return re.sub(r"\\\r?\n[ \t]*", " ", sem_comentarios(rel, "#"))


# opcoes globais do dbt que levam um valor: o que vem depois delas nao e subcomando
_OPCAO_COM_VALOR = (r"(?:-t|--(?:target|profile|state|defer-state|indirect-selection|log-level|"
                    r"log-level-file|log-format|log-format-file|log-path|log-file-max-bytes|"
                    r"printer-width|warn-error-options|partial-parse-file-path))")
_VALOR = r"""(?:"[^"\n]*"|'[^'\n]*'|\$\{\{[^}\n]*\}\}|[^\s"';&|]+)"""
RODA_TESTES = re.compile(
    r"""(?i)\bdbt\}?["']?(?:\s+(?:%s(?:=|\s+)%s|(?!%s(?![\w-]))--?[\w-]+(?:=%s)?))*\s+(build|test)\b"""
    % (_OPCAO_COM_VALOR, _VALOR, _OPCAO_COM_VALOR, _VALOR))

# o caminho do script de promocao: relativo, absoluto ou a partir de uma variavel
_SCRIPT = (r"""["']?(?:(?:\.\.?/)+|\$\{\{[^}\n]*\}\}["']?/|(?=[$~/])[^\s;&|]*/)?"""
           r"""ci/promover\.sh(?:["'](?![\w./,-])|(?![\w./,"'-]))""")
# chamado por um shell (menos -n, que so le), ou o proprio script no lugar de um comando
_CHAMA = re.compile(
    r"(?<![\w.-])(?:bash|sh)(?:\s+(?:-(?![a-zA-Z]*n)[a-zA-Z]*o\s+\w+|-(?![a-zA-Z]*n)[a-zA-Z]+))*"
    r"\s+" + _SCRIPT + "|"
    r"(?:^[ \t]*(?:(?:-[ \t]+)?run:[ \t]*[\"']?)?|(?:&&|\|\||;|\bif\b|\bthen\b|\bdo\b)[ \t]*|"
    r"\bdocker[ \t]+compose[ \t]+(?:exec|run)(?:[ \t]+-[eu][ \t]+\S+|[ \t]+-\S+)*[ \t]+[\w.-]+[ \t]+)"
    r"(?:(?:env|time|exec|sudo|timeout[ \t]+\S+)[ \t]+|[A-Za-z_]\w*=\S*[ \t]+)*" + _SCRIPT, re.M)


def roda_os_testes(rel):
    return bool(RODA_TESTES.search(comandos(rel)))


# ------------------------------------------------------------- etapa 0
def verificar_e0(estados):
    itens = []
    for s in ("postgres", "airflow", "prometheus", "grafana"):
        e = estados.get(s, "ausente")
        itens.append(item(e == "healthy", "serviço %s no ar" % s,
                          "serviço %s está '%s' (make subir; veja make status)" % (s, e)))
    if estados.get("postgres") == "healthy":
        try:
            n = contar("loja.pedidos")
        except Exception:                          # noqa: BLE001
            n = None
        itens.append(item(n == 865, "a origem está carregada (865 pedidos de agosto em loja.pedidos)",
                          "a origem não está carregada (make carregar): loja.pedidos tem %s" % n))
    return itens


# ------------------------------------------------------------- etapa 1
def verificar_e1(estados):
    itens = []
    rel = "revisao/revisao.md"
    if not existe(rel):
        return [item(False, "", "falta %s (copie de revisao/revisao.exemplo.md e preencha)" % rel)]
    t = texto(rel)
    abertos = t.count("[ ]")
    itens.append(item(abertos == 0, "a revisão foi preenchida: nenhum item em aberto",
                      "ainda há %d item(ns) marcados com [ ] em %s" % (abertos, rel)))
    itens.append(item("[x]" in t.lower() and t.lower().count("[x]") >= 4,
                      "a revisão confere os pontos pedidos",
                      "marque os itens da revisão com [x] em %s" % rel))
    cod, saida = git("rev-parse", "--abbrev-ref", "HEAD")
    ramo = saida if cod == 0 else ""
    itens.append(item(cod != 0 or ramo not in ("main", "master", "HEAD"),
                      "você está num ramo de trabalho (%s), não no main" % (ramo or "?"),
                      "crie um ramo antes de mudar: git switch -c aula/carga-noturna"))
    return itens


# ------------------------------------------------------------- etapa 2
def _dbt(args):
    return rodar("cd %s && %s %s --profiles-dir %s 2>&1" % (PROJETO, DBT, args, PROJETO))


# o dbt colore e carimba a hora mesmo sem terminal
_ENFEITE = re.compile(r"\x1b\[[0-9;]*m")
_HORA = re.compile(r"^\d\d:\d\d:\d\d(\.\d+)?  ")
# onde comeca e onde acaba o relato de um erro na saida do dbt
_COMECO = re.compile(r"(Failure in |([A-Z][a-z]+ )?Error( in |$))")
_FIM = re.compile(r"(Done\. PASS=|Finished running|Completed with)")
_SEM_TABELA = re.compile(r'relation "[^"]+" does not exist')
# nome errado no ref()/source(): o dbt so avisa, deixa o teste de fora e sai com 0
_IGNORADO = re.compile(r"Test '[^']+' \(tests/[^)]+\) depends on a (node|source) named .+ "
                       r"which (was not found|is disabled)")
MAX_LINHAS_ERRO = 20


def _limpar_saida(saida):
    return [_HORA.sub("", _ENFEITE.sub("", l)).rstrip() for l in saida.splitlines()]


def _erros_dbt(linhas):
    """Os relatos de erro (um bloco de linhas por erro) na saida do dbt."""
    blocos, atual = [], None
    for linha in linhas:
        s = linha.strip()
        if _COMECO.match(s):
            atual = [s]
            blocos.append(atual)
        elif _FIM.match(s):
            atual = None
        elif atual is not None and s and not s.lower().startswith("compiled code at"):
            atual.append(linha)
    return blocos


def _falha_dbt(saida, sem_carga):
    """A mensagem de quando o dbt test falha: sempre com o que o dbt disse."""
    linhas = _limpar_saida(saida)
    blocos = _erros_dbt(linhas)
    outros = [b for b in blocos if not _SEM_TABELA.search("\n".join(b))]
    if sem_carga and blocos and not outros:
        faltam = sorted({_SEM_TABELA.search("\n".join(b)).group(0) for b in blocos})
        return ("a carga ainda não rodou, então os testes não têm tabela para ler: "
                "rode make dag d=2026-08-30 e confira de novo\n      o dbt disse: %s" % "; ".join(faltam))
    # sem um relato reconhecido, vale o fim da saida
    relato = [l for b in outros or blocos for l in b] or [l for l in linhas if l.strip()][-10:]
    if not relato:
        return "dbt test falhou"
    if len(relato) > MAX_LINHAS_ERRO:
        relato = relato[:MAX_LINHAS_ERRO] + ["..."]
    return "dbt test falhou:\n" + "\n".join("      " + l for l in relato)


def verificar_e2(estados):
    itens = []
    pasta = "dbt_project/tests"
    testes = []
    if existe(pasta):
        testes = [n for n in os.listdir(arquivo(pasta)) if n.endswith(".sql")]
    itens.append(item(len(testes) >= 2,
                      "você escreveu %d teste(s) de dados em %s" % (len(testes), pasta),
                      "escreva pelo menos 2 testes de dados em %s (veja o roteiro)" % pasta))
    if estados.get("airflow") == "healthy" and testes:
        # sem --no-partial-parse o aviso de teste ignorado so sai na primeira vez
        cod, saida = _dbt("--no-partial-parse test --select test_type:singular")
        ignorados = [l for l in _limpar_saida(saida) if _IGNORADO.search(l)]
        falha = ""
        if ignorados:
            falha = ("o dbt ignorou um teste seu, que por isso nunca rodou; confira o nome "
                     "dentro de ref() ou source():\n" + "\n".join("      " + l for l in ignorados))
        elif cod != 0:
            falha = _falha_dbt(saida, not tabela_existe("%s.stg_pedidos" % ambiente()))
        itens.append(item(not falha, "os seus testes de dados passam na tabela boa", falha))
    return itens


# ------------------------------------------------------------- etapa 3
def verificar_e3(estados):
    itens = []
    itens.append(item(existe("ci/promover.sh"), "existe o script de promoção ci/promover.sh",
                      "falta ci/promover.sh (promove dev -> homolog -> prod só se os testes passam)"))
    itens.append(item(existe(".github/workflows/ci.yml"), "existe a esteira .github/workflows/ci.yml",
                      "falta .github/workflows/ci.yml"))
    if existe("ci/promover.sh"):
        itens.append(item(roda_os_testes("ci/promover.sh"),
                          "a promoção tem portão de testes (dbt test/build)",
                          "a promoção precisa rodar os testes antes de promover (dbt test)"))
    if existe(".github/workflows/ci.yml"):
        chama = _CHAMA.search(comandos(".github/workflows/ci.yml"))
        portao = chama and existe("ci/promover.sh") and roda_os_testes("ci/promover.sh")
        itens.append(item(portao or roda_os_testes(".github/workflows/ci.yml"),
                          "a esteira roda os testes (dbt test/build)",
                          "a esteira ainda não roda os testes: ponha o dbt build em .github/workflows/ci.yml"))
    return itens


# ------------------------------------------------------------- etapa 4
def _gold():
    return "%s.fct_pedidos_dia" % ambiente()


def verificar_e4(estados):
    itens = []
    if estados.get("airflow") == "healthy":
        cod, saida = rodar("airflow dags list-import-errors 2>/dev/null")
        tem_erro = "carga_noturna" in saida
        itens.append(item(not tem_erro, "a DAG carga_noturna carrega sem erro de import",
                          "a DAG tem erro de import: %s" % saida.strip()[-200:]))
    ok_gold = tabela_existe(_gold())
    itens.append(item(ok_gold, "a gold %s existe (a DAG rodou)" % _gold(),
                      "a gold %s não existe; rode a carga: make dag d=2026-08-31" % _gold()))
    if ok_gold:
        n = contar(_gold())
        itens.append(item(n == 31, "a gold tem os 31 dias de agosto",
                          "a gold tem %s dia(s), e deveria ter 31" % n))
    return itens


# ------------------------------------------------------------- etapa 5
def verificar_e5(estados):
    import json
    itens = []
    rel = "config/retentativas.json"
    if not existe(rel):
        return [item(False, "", "falta %s: escreva a politica de retentativas (veja o roteiro)" % rel)]
    try:
        cfg = json.loads(texto(rel))
    except Exception:                              # noqa: BLE001
        return [item(False, "", "%s não é um JSON válido" % rel)]
    itens.append(item(int(cfg.get("retries", 0)) >= 2,
                      "a carga tenta de novo (retries = %s)" % cfg.get("retries"),
                      "ponha retries >= 2 em %s" % rel))
    itens.append(item(bool(cfg.get("espera_crescente")),
                      "a espera entre tentativas cresce (espera_crescente)",
                      "ligue espera_crescente em %s para a falha passageira não acordar ninguém" % rel))
    return itens


# ------------------------------------------------------------- etapa 6
def verificar_e6(estados):
    itens = []
    gold = _gold()
    if not tabela_existe(gold):
        return [item(False, "", "a gold %s não existe; faça a etapa 4 primeiro" % gold)]
    n = contar(gold)
    itens.append(item(n == 31, "a gold tem os 31 dias de agosto",
                      "a gold tem %s dia(s); rode: make backfill de=2026-08-01 ate=2026-08-31" % n))
    # uma carga so ja cria os 31 dias: o backfill se prova pelas cargas verdes
    # (ops.frescor ganha o dia na ultima tarefa da DAG)
    verdes = 0
    if tabela_existe("ops.frescor"):
        verdes = valor("SELECT count(*) FROM ops.frescor "
                       "WHERE dia BETWEEN '2026-08-01' AND '2026-08-31'")
    itens.append(item(verdes == 31, "a carga terminou verde em cada um dos 31 dias de agosto",
                      "a carga terminou verde em %s dos 31 dias de agosto; rode: "
                      "make backfill de=2026-08-01 ate=2026-08-31" % verdes))
    # o total do backfill tem que bater com a conta direta na origem
    total_gold = valor("SELECT coalesce(sum(n_pedidos),0) FROM %s" % gold)
    total_fonte = valor("SELECT count(*) FROM loja.pedidos "
                        "WHERE criado_em::date BETWEEN '2026-08-01' AND '2026-08-31'")
    itens.append(item(total_gold == total_fonte,
                      "o total do backfill bate com a origem (%s pedidos)" % total_fonte,
                      "o total da gold (%s) não bate com a origem (%s)" % (total_gold, total_fonte)))
    return itens


# ------------------------------------------------------------- etapa 7
def verificar_e7(estados):
    itens = []
    porta = os.getenv("PORTA_PROMETHEUS", "9642")
    # dentro do container do airflow, o prometheus e alcancado pelo nome do servico
    base = "http://prometheus:9090"
    cod, saida = rodar("curl -fsS %s/api/v1/rules 2>/dev/null" % base)
    itens.append(item(cod == 0 and "CargaNoturnaFalhou" in saida,
                      "o Prometheus carregou o alerta CargaNoturnaFalhou",
                      "o Prometheus não respondeu com o alerta (serviço no ar? make status)"))
    cod, saida = rodar("curl -fsS %s/api/v1/targets 2>/dev/null" % base)
    itens.append(item(cod == 0 and '"health":"up"' in saida,
                      "o Prometheus está coletando as métricas do Airflow",
                      "o alvo de métricas do Airflow não está 'up' no Prometheus"))
    # a ultima medida guardada, e nao a de agora: os contadores do statsd zeram no make derruba
    cod, saida = rodar("curl -fsSG '%s/api/v1/query' --data-urlencode "
                       "'query=last_over_time(airflow_tarefas_sucesso_total[90d])' 2>/dev/null" % base)
    itens.append(item(cod == 0 and '"value"' in saida,
                      "já há métricas da carga noturna no Prometheus",
                      "rode a carga (make dag d=2026-08-30) para gerar métricas"))
    itens.append(item(existe("observabilidade/grafana/provisionamento/dashboards/carga_noturna.json"),
                      "o painel do Grafana está provisionado",
                      "falta o painel do Grafana"))
    return itens


# ------------------------------------------------------------- etapa 8
def verificar_e8(estados):
    itens = []
    if not tabela_existe("ops.frescor"):
        return [item(False, "", "ops.frescor não existe; rode a carga para gravar o frescor")]
    n = contar("ops.frescor")
    itens.append(item(n >= 1, "o frescor da gold foi gravado (ops.frescor)",
                      "ops.frescor está vazia; rode a carga noturna"))
    itens.append(item(existe("ops/slo.sql"), "existe a consulta de SLO (ops/slo.sql)",
                      "falta ops/slo.sql (a meta de frescor: a gold tem que estar atualizada)"))
    if existe("ops/slo.sql"):
        sql = sem_comentarios("ops/slo.sql", "--").lower()
        itens.append(item("ops.frescor" in sql or "fct_pedidos_dia" in sql,
                          "a consulta de SLO lê o frescor ou a gold",
                          "ops/slo.sql ainda não lê ops.frescor nem a gold: complete a consulta"))
    return itens


# ------------------------------------------------------------- etapa 9
def verificar_e9(estados):
    itens = []
    itens.append(item(existe("docs/runbook.md"), "existe o runbook (docs/runbook.md)",
                      "falta docs/runbook.md: o passo a passo para voltar do incidente"))
    if existe("docs/runbook.md"):
        t = texto("docs/runbook.md").lower()
        itens.append(item(("ia" in t or "sugest" in t) and "confer" in t,
                          "o runbook registra a sugestão da IA e a conferência humana",
                          "o runbook precisa registrar a causa sugerida pela IA e que ela foi conferida"))
        modelo = [l.strip() for l in texto("docs/runbook.exemplo.md").splitlines()
                  if l.startswith("- (")]
        escrito = {l.strip() for l in texto("docs/runbook.md").splitlines()}
        sobra = [l for l in modelo if l in escrito]
        itens.append(item(not sobra, "nenhum item do modelo ficou em branco",
                          "o runbook ainda tem %d item(ns) do modelo sem preencher "
                          "(as linhas entre parênteses)" % len(sobra)))
    # depois do incidente e do runbook, a gold volta a existir
    itens.append(item(tabela_existe(_gold()),
                      "o serviço voltou: a gold %s existe de novo" % _gold(),
                      "a gold não existe; siga o runbook para recuperar a carga"))
    return itens


VERIFICADORES = {0: verificar_e0, 1: verificar_e1, 2: verificar_e2, 3: verificar_e3,
                 4: verificar_e4, 5: verificar_e5, 6: verificar_e6, 7: verificar_e7,
                 8: verificar_e8, 9: verificar_e9}


def conferir(e, estados):
    e = int(e)
    titulo = ETAPAS[e][0]
    itens = VERIFICADORES[e](estados)
    print()
    print("  %sEtapa %d — %s%s" % (N, e, titulo, F))
    for ok, t in itens:
        if not t:
            continue
        print("  %s %s" % (V + "✅" + F if ok else R + "❌" + F, t))
    print()
    ruins = [t for ok, t in itens if not ok and t]
    if ruins:
        # o detalhe (varias linhas) ja saiu no item: aqui so o resumo
        print("%s❌ Ainda não: %s%s" % (R, ruins[0].splitlines()[0].rstrip(":"), F))
        return 1
    print("%s✅ Etapa %d conferida.%s" % (V, e, F))
    return 0


def _parse_estados(s):
    d = {}
    for par in (s or "").split(","):
        if "=" in par:
            k, v = par.split("=", 1)
            d[k.strip()] = v.strip()
    return d


def status():
    print()
    print("  %sO seu caminho na trilha%s" % (N, F))
    print()
    feitas = 0
    estados = {"postgres": "healthy", "airflow": "healthy"}
    for e in CONTAM:
        titulo, pasta = ETAPAS[e]
        try:
            ok = conferir_silencioso(e, estados)
        except Exception:                          # noqa: BLE001
            ok = False
        marca = V + "✅" + F if ok else C + "⏳" + F
        if ok:
            feitas += 1
        print("  %s  Etapa %d  %-32s %s" % (marca, e, titulo, (pasta + "/README.md") if pasta else ""))
    print()
    print("  %d de %d etapas com prova concluídas" % (feitas, len(CONTAM)))
    if feitas == len(CONTAM):
        print("  %s🏁 Trilha completa. Siga para os chamados do dia a dia: make cenarios%s" % (V, F))
    print()


def conferir_silencioso(e, estados):
    itens = VERIFICADORES[int(e)](estados)
    return all(ok for ok, t in itens if t)


def main(args):
    if not args:
        status()
        return 0
    if args[0] == "status":
        status()
        return 0
    if args[0] == "conferir":
        e = args[1]
        estados = _parse_estados(args[2] if len(args) > 2 else "")
        return conferir(e, estados)
    print("uso: python -m liga.trilha status | conferir <e> <estados>")
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
