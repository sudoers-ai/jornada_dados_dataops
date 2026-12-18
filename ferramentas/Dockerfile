# Caixa de ferramentas do laboratorio: Apache Airflow (orquestrador) com o
# dbt instalado num ambiente isolado, para nao brigar com as dependencias do
# Airflow. O aluno nao instala nada na maquina.
FROM apache/airflow:2.9.3-python3.11

USER root
RUN apt-get update \
 && apt-get install -y --no-install-recommends git postgresql-client curl \
 && rm -rf /var/lib/apt/lists/*

# dbt num venv proprio (chamado por caminho absoluto: /opt/dbt-venv/bin/dbt)
RUN python -m venv /opt/dbt-venv \
 && /opt/dbt-venv/bin/pip install --no-cache-dir "dbt-postgres==1.8.2" \
 && chown -R airflow: /opt/dbt-venv

ENV TZ=America/Sao_Paulo \
    PYTHONPATH=/opt/dataops \
    DBT=/opt/dbt-venv/bin/dbt

USER airflow
