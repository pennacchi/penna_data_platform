-- ============================================================================
-- PostgreSQL Initialization Script
-- ============================================================================
-- Script executado automaticamente na primeira inicialização do PostgreSQL

-- Criar banco de dados do Airflow
SELECT 'CREATE DATABASE airflow_db'
WHERE NOT EXISTS (
    SELECT FROM pg_database WHERE datname = 'airflow_db'
)\gexec

-- Criar schema de auditoria (opcional, para futuro)
CREATE SCHEMA IF NOT EXISTS audit;

-- Definir permissões
GRANT ALL PRIVILEGES ON DATABASE airflow_db TO postgres;

-- Conectar ao banco penna_data_platform
\c penna_data_platform

-- Criar extensões úteis
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Criar schemas principais
CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;
CREATE SCHEMA IF NOT EXISTS metadata;

-- Criar tabela de metadados de execução (para rastreamento de cargas)
CREATE TABLE IF NOT EXISTS metadata.execution_log (
    execution_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    source_name VARCHAR(255) NOT NULL,
    target_schema VARCHAR(50) NOT NULL,
    target_table VARCHAR(255) NOT NULL,
    row_count INTEGER,
    execution_start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    execution_end_time TIMESTAMP,
    status VARCHAR(20) DEFAULT 'IN_PROGRESS',
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Criar índices para melhor performance
CREATE INDEX IF NOT EXISTS idx_execution_log_source ON metadata.execution_log(source_name);
CREATE INDEX IF NOT EXISTS idx_execution_log_date ON metadata.execution_log(execution_start_time);
CREATE INDEX IF NOT EXISTS idx_execution_log_status ON metadata.execution_log(status);

-- Definir permissões para schemas
GRANT USAGE ON SCHEMA raw, bronze, silver, gold, metadata TO postgres;
GRANT CREATE ON SCHEMA raw, bronze, silver, gold, metadata TO postgres;

-- Output de confirmação
SELECT 'PostgreSQL initialization completed successfully' AS status;
