-- Roda uma vez, na primeira subida do Postgres (como superusuario, no banco liga).
-- Cria o banco de metadados do Airflow e os schemas do laboratorio:
--   loja     a origem transacional (o e-commerce da Liga)
--   dev      o ambiente de desenvolvimento do dbt
--   homolog  o ambiente de homologacao
--   prod     a producao (o que o painel e a diretoria leem)
--   ops      as tabelas de operacao: frescor, SLO e o diario de incidentes
SELECT 'CREATE DATABASE airflow'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'airflow')\gexec

CREATE SCHEMA IF NOT EXISTS loja;
CREATE SCHEMA IF NOT EXISTS dev;
CREATE SCHEMA IF NOT EXISTS homolog;
CREATE SCHEMA IF NOT EXISTS prod;
CREATE SCHEMA IF NOT EXISTS ops;
