# Plano de Execução - Construção da Plataforma de Dados

## Visão Geral

O plano está dividido em **7 fases principais**, progredindo do ambiente base até a plataforma operacional completa.

---

## Fase 1: Fundação e Infraestrutura (Semanas 1-2)

### Objetivos
- Estabelecer repositório Git e estrutura base
- Configurar ambiente local reproduzível com Docker Compose
- Criar infraestrutura inicial para desenvolvimento

### Tarefas

#### 1.1 Inicialização do Projeto
- [✅] Inicializar repositório Git
- [✅] Criar estrutura de pastas base (airflow/, src/, dbt/, infra/, data_contract/, tests/, docs/)
- [✅] Criar arquivo `.gitignore` apropriado
- [✅] Adicionar `.env.example` com variáveis de ambiente
- [✅] Criar README.md com instruções de setup

#### 1.2 Configuração Docker Compose
- [✅] Criar `docker-compose.yml` com:
  - PostgreSQL 13+
  - Apache Airflow (versão estável)
  - MinIO (S3-compatible)
  - Volumes persistentes para dados
- [✅] Configurar networking entre serviços
- [✅] Criar script `./scripts/setup-local.sh` para inicializar ambiente
- [✅] Documentar requisitos (Docker, Docker Compose)

#### 1.3 Configuração Inicial do Airflow
- [ ] Criar `airflow/config/airflow.cfg` customizado
- [ ] Configurar `AIRFLOW_HOME` e variáveis de ambiente
- [ ] Criar pasta `airflow/dags/` com exemplo simples
- [ ] Criar folder `airflow/plugins/` para plugins customizados
- [ ] Testar acesso à interface Airflow (localhost:8080)

#### 1.4 Configuração PostgreSQL
- [ ] Criar script de inicialização do banco
- [ ] Criar usuários para diferentes ambientes
- [ ] Documentar credenciais de desenvolvimento

#### 1.5 Configuração MinIO
- [ ] Criar bucket padrão
- [ ] Configurar credenciais padrão
- [ ] Testar acesso à interface MinIO (localhost:9001)
- [ ] Documentar estrutura de buckets

**Entrega**: Repositório com infraestrutura local funcional. Todos os serviços executáveis via `docker-compose up`.

---

## Fase 2: Núcleo Python - Estrutura Base (Semanas 3-4)

### Objetivos
- Estabelecer pacote Python principal
- Implementar framework de validação e configuração
- Criar camada de abstração para credenciais

### Tarefas

#### 2.1 Setup do Pacote Python
- [ ] Criar `src/penna_data_platform/` como pacote
- [ ] Adicionar `setup.py` ou `pyproject.toml`
- [ ] Criar `requirements.txt` com dependências base:
  - pydantic
  - pandera
  - pandas
  - sqlalchemy
  - python-dotenv
- [ ] Configurar estrutura de logging
- [ ] Criar `__init__.py` para módulos principais

#### 2.2 Framework de Contratos (YAML)
- [ ] Criar modelos Pydantic em `src/penna_data_platform/metadata/`:
  - `DataSourceContract` (definição geral da fonte)
  - `ColumnDefinition` (definição de coluna)
  - `ExtractionConfig` (configurações de extração)
  - `ValidationRules` (regras de validação)
  - `LoadConfig` (configurações de carga)
- [ ] Implementar parser YAML que valida contra modelos Pydantic
- [ ] Criar documentação de estrutura YAML

#### 2.3 Camada de Credenciais
- [ ] Criar `src/penna_data_platform/credentials/`:
  - Interface abstrata `CredentialProvider`
  - Implementação `AirflowConnectionProvider` (lê connections do Airflow)
  - Implementação `EnvVarProvider` (lê do `.env`)
  - Implementação `SecretsManagerProvider` (interface para futura integração)
- [ ] Implementar cache e refresh de credenciais
- [ ] Criar testes unitários para providers

#### 2.4 Camada de Banco de Dados
- [ ] Criar `src/penna_data_platform/db/`:
  - `ConnectionFactory` com suporte a PostgreSQL (extensível)
  - Utilities para criar/verificar schemas
  - Base para future suporte a outros bancos
- [ ] Implementar pool de conexões com SQLAlchemy
- [ ] Criar testes de integração com PostgreSQL local

#### 2.5 Exceções e Utilitários
- [ ] Criar `src/penna_data_platform/common/`:
  - Exceções customizadas
  - Utilitários de logging
  - Helpers para manipulação de dados
  - Decorators para retry, timeout
- [ ] Criar testes unitários

**Entrega**: Pacote Python funcional com estrutura de contratos, credenciais e acesso a banco de dados.

---

## Fase 3: Extratores (Semanas 5-6)

### Objetivos
- Implementar conectores para diferentes fontes de dados
- Criar framework abstrato para extratores
- Implementar primeiro conjunto de extratores

### Tarefas

#### 3.1 Framework de Extratores
- [ ] Criar `src/penna_data_platform/extractors/`:
  - Classe abstrata `BaseExtractor`
  - Interface para `extract(contract) -> DataFrame`
  - Implementar logging de execução
  - Implementar retry automático
- [ ] Criar factory para instanciar extratores baseado em tipo de fonte

#### 3.2 Extrator de Banco de Dados Relacional
- [ ] Criar `extractors/relational_db.py`:
  - Suporte a SELECT customizado ou table/query do contrato
  - Validação de conexão
  - Tratamento de tipos de dados
  - Paginação para grandes volumes
- [ ] Criar testes de integração
- [ ] Documentação

#### 3.3 Extrator de Arquivo (CSV, Parquet, Excel)
- [ ] Criar `extractors/file_extractor.py`:
  - Suporte a múltiplos formatos
  - Detecção automática de encoding
  - Normalização de tipos de dados
  - Tratamento de erros de parsing
- [ ] Criar testes

#### 3.4 Extrator de API REST (Opcional para MVP)
- [ ] Criar `extractors/api_extractor.py`:
  - Suporte a paginação
  - Tratamento de autenticação (Bearer, Basic, API Key)
  - Rate limiting
  - Retry automático
- [ ] Criar testes

#### 3.5 Extrator de SharePoint (Opcional para MVP)
- [ ] Criar `extractors/sharepoint_extractor.py`
- [ ] Integração com Microsoft Graph API
- [ ] Criar testes

#### 3.6 Exemplo de Contrato YAML
- [ ] Criar `data_contract/example_postgres_database/sample_table.yaml`
- [ ] Criar `data_contract/example_file_source/sample_file.yaml`
- [ ] Documentar estrutura

**Entrega**: Extratores funcionais para bancos de dados e arquivos, com testes e documentação.

---

## Fase 4: Validadores e Loaders (Semanas 7-8)

### Objetivos
- Implementar validação de dados contra contratos
- Implementar loaders para armazenamento e banco

### Tarefas

#### 4.1 Framework de Validadores
- [ ] Criar `src/penna_data_platform/validators/`:
  - Classe abstrata `BaseValidator`
  - Integração com Pandera para validação estrutural
  - Validação de tipos de dados
  - Validação de regras customizadas
  - Geração de relatório de validação
- [ ] Criar testes

#### 4.2 Validador de Contrato
- [ ] Implementar validação contra esquema do contrato YAML
- [ ] Validação de colunas esperadas
- [ ] Validação de tipos
- [ ] Validação de regras (null, ranges, regex, etc.)
- [ ] Relatório detalhado de erros
- [ ] Criar testes

#### 4.3 Framework de Loaders
- [ ] Criar `src/penna_data_platform/loaders/`:
  - Classe abstrata `BaseLoader`
  - Interface para `load(df, destination, contract) -> LoadResult`
- [ ] Implementar logging e rastreamento de cargas

#### 4.4 Loader para PostgreSQL (Bronze)
- [ ] Criar `loaders/postgres_loader.py`:
  - Criar tabela automaticamente baseado no contrato
  - Estratégias de carga (INSERT, UPSERT, REPLACE)
  - Tratamento de conflitos e duplicatas
  - Rollback em caso de erro
  - Metadata de carga (timestamp, source, row_count)
- [ ] Criar testes de integração

#### 4.5 Loader para Object Storage (MinIO/S3)
- [ ] Criar `loaders/s3_loader.py`:
  - Upload de arquivos Parquet
  - Particionamento (ano/mês/dia)
  - Naming convention padrão
  - Verificação de integridade (checksums)
- [ ] Criar testes

#### 4.6 Integração Storage + Validators + Loaders
- [ ] Criar `src/penna_data_platform/storage/`:
  - `StorageManager` para coordenar S3/MinIO
  - Métodos para upload, download, list
  - Limpeza automática de staging
- [ ] Criar testes

**Entrega**: Pipeline completo de validação e carga, com testes e documentação.

---

## Fase 5: Orquestração com Airflow (Semanas 9-10)

### Objetivos
- Implementar DAGs base para execução de pipelines
- Integrar com componentes Python implementados
- Criar operadores customizados

### Tarefas

#### 5.1 Operadores Customizados do Airflow
- [ ] Criar `airflow/plugins/operators/`:
  - `ExtractOperator`: chama extrator apropriado
  - `ValidateOperator`: chama validador
  - `LoadOperator`: chama loader
- [ ] Implementar tratamento de erros e retry

#### 5.2 Sensores Customizados (Opcional)
- [ ] Criar `airflow/plugins/sensors/`:
  - `S3FileSensor`: detecta novo arquivo em MinIO
  - `DBTableSensor`: monitora tabela

#### 5.3 DAG Genérica
- [ ] Criar `airflow/dags/generic_pipeline.py`:
  - Template parametrizável
  - Lê lista de contratos YAML
  - Gera tasks dinamicamente
  - Extract → Validate → Load → Notify
- [ ] Implementar tratamento de falhas
- [ ] Criar testes de DAG

#### 5.4 DAG de Exemplo
- [ ] Criar `airflow/dags/example_postgres_extraction.py`
- [ ] Criar `airflow/dags/example_file_extraction.py`
- [ ] Documentar

#### 5.5 Configuração de Connections no Airflow
- [ ] Criar script para popular connections via Airflow CLI
- [ ] Documentar tipos de connections necessários
- [ ] Criar exemplo `.env.example` para dev

#### 5.6 Monitoramento e Notificações
- [ ] Implementar callbacks de sucesso/falha
- [ ] Criar operador de notificação (logs)
- [ ] Integrar com email (futura integração)

**Entrega**: Airflow totalmente operacional executando pipelines via Python.

---

## Fase 6: Transformação com DBT (Semanas 11-12)

### Objetivos
- Criar modelos DBT para camadas Silver e Gold
- Implementar testes de dados
- Gerar documentação

### Tarefas

#### 6.1 Configuração DBT
- [ ] Criar `dbt/dbt_project.yml`
- [ ] Configurar profiles.yml para PostgreSQL local
- [ ] Criar estrutura de diretórios:
  - `dbt/models/bronze/` (referência às tabelas raw)
  - `dbt/models/silver/` (modelos limpos e normalizados)
  - `dbt/models/gold/` (modelos de negócio finais)
  - `dbt/tests/` (testes customizados)
  - `dbt/macros/` (macros reutilizáveis)

#### 6.2 Modelos Silver (Exemplo)
- [ ] Criar modelo de dimensão (ex: dim_cliente)
- [ ] Criar modelo de fato (ex: fato_vendas)
- [ ] Implementar lógica de deduplicação
- [ ] Implementar soft deletes
- [ ] Adicionar metadados (created_at, updated_at)

#### 6.3 Modelos Gold (Exemplo)
- [ ] Criar modelo de negócio final
- [ ] Implementar agregações conforme necessário
- [ ] Adicionar descrições e documentação

#### 6.4 Testes de Dados
- [ ] Criar testes generalizados:
  - not_null para chaves
  - unique para IDs
  - relationships entre fatos e dimensões
- [ ] Criar testes customizados para regras de negócio
- [ ] Documentar testes

#### 6.5 Macros DBT
- [ ] Criar macros para tarefas repetitivas
- [ ] Macro para soft delete
- [ ] Macro para geração de surrogate keys

#### 6.6 Documentação
- [ ] Gerar `dbt docs` com descrições
- [ ] Criar schema.yml descrevendo modelos
- [ ] Documentar lineage

**Entrega**: DBT totalmente funcional com modelos testados e documentados.

---

## Fase 7: Integração e Operacionalização (Semanas 13-14)

### Objetivos
- Integrar DBT ao Airflow
- Implementar CI/CD
- Criar documentação e runbooks

### Tarefas

#### 7.1 Integração Airflow + DBT
- [ ] Criar operador `DbtRunOperator` no Airflow
- [ ] Criar DAG para execução de `dbt run` e `dbt test`
- [ ] Integrar com pipeline de extração/carga
- [ ] Flow: Extract → Load Bronze → DBT Silver/Gold

#### 7.2 Validação de Contratos em CI/CD
- [ ] Criar script de validação de YAMLs
- [ ] Validar schemaYAML contra modelos Pydantic
- [ ] Testar parsers de contrato

#### 7.3 CI/CD com GitHub Actions (ou GitLab CI)
- [ ] Criar pipeline que executa:
  - Linting Python (flake8, black)
  - Testes unitários (pytest)
  - Testes de contratos
  - `dbt compile` + `dbt test`
  - Validação de DAGs Airflow
- [ ] Documentar

#### 7.4 Runbooks e Documentação Operacional
- [ ] Criar guia de execução manual
- [ ] Documentar troubleshooting comum
- [ ] Criar guia de adição de novas fontes
- [ ] Criar guia de desenvolvimento

#### 7.5 Testes de Integração
- [ ] Teste end-to-end: Extract → Validate → Load → Transform
- [ ] Testar com dados reais de exemplo
- [ ] Validar qualidade final dos dados

#### 7.6 Monitoramento e Logs
- [ ] Centralizar logs em único arquivo/diretório
- [ ] Implementar rastreamento de pipeline execution
- [ ] Criar dashboard simples com métricas

**Entrega**: Plataforma completamente operacional, testada e documentada.

---

## Fase 8 (Pós-MVP): Melhorias e Extensões

### Funcionalidades Futuras
- [ ] Suporte a APIs REST com paginação
- [ ] Integração com SharePoint
- [ ] Secrets Manager (AWS Secrets Manager, Azure Key Vault)
- [ ] Suporte a bancos analíticos (Snowflake, BigQuery)
- [ ] Data Quality Framework avançado
- [ ] Dashboard de monitoramento (Grafana/Superset)
- [ ] Testes de performance
- [ ] Deploy em containers (Kubernetes)
- [ ] Backup e disaster recovery

---

## Timeline Resumida

| Fase | Descrição | Duração | Semanas |
|------|-----------|---------|---------|
| 1 | Fundação e Infraestrutura | 2 | 1-2 |
| 2 | Núcleo Python | 2 | 3-4 |
| 3 | Extratores | 2 | 5-6 |
| 4 | Validadores e Loaders | 2 | 7-8 |
| 5 | Orquestração Airflow | 2 | 9-10 |
| 6 | Transformação DBT | 2 | 11-12 |
| 7 | Integração e Operacionalização | 2 | 13-14 |
| **TOTAL** | **MVP Completo** | **14 semanas** | - |

---

## Critérios de Sucesso por Fase

### Fase 1 ✓
- [ ] `docker-compose up` executa todos os serviços
- [ ] Airflow UI acessível
- [ ] PostgreSQL respondendo a queries
- [ ] MinIO bucket criado

### Fase 2 ✓
- [ ] Pacote Python importável
- [ ] Contratos YAML validáveis
- [ ] Conexão a PostgreSQL funcional
- [ ] Testes passando

### Fase 3 ✓
- [ ] Extrator de BD extrai dados com sucesso
- [ ] Extrator de arquivo processa CSV/Parquet
- [ ] DataFrames retornados com tipos corretos

### Fase 4 ✓
- [ ] Dados extraídos validam contra contrato
- [ ] Dados carregam em PostgreSQL corretamente
- [ ] Dados salvam em S3/MinIO
- [ ] Metadata de carga registrada

### Fase 5 ✓
- [ ] DAG executa extract → validate → load
- [ ] Logs visíveis no Airflow
- [ ] Erros tratados apropriadamente

### Fase 6 ✓
- [ ] Modelos Silver compilam e executam
- [ ] Modelos Gold compilam e executam
- [ ] Testes passam
- [ ] Documentação gerada

### Fase 7 ✓
- [ ] Pipeline completo (Extract → Transform → Load)
- [ ] CI/CD validando código
- [ ] Documentação operacional completa
- [ ] Testes end-to-end passando

---

## Recomendações

1. **Priorize o MVP**: Foque nas fases 1-7 com suporte inicial a PostgreSQL e arquivos
2. **APIs e SharePoint**: Deixe para pós-MVP (Fase 8)
3. **Testes**: Implemente testes desde o início de cada fase
4. **Documentação**: Mantenha documentação atualizada à medida que avança
5. **Git**: Commit frequente com mensagens descritivas
6. **Revisão**: Ao final de cada fase, revise entrega antes de começar a próxima
