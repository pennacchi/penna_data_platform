# Penna Data Platform

Uma plataforma moderna de integração, transformação e orquestração de dados, construída com Python, Apache Airflow, DBT Core, PostgreSQL e object storage.

## 🎯 Objetivo

Construir uma plataforma de dados escalável que permite:

- **Gestão de credenciais**: resolução segura de acessos para bancos de dados, APIs e SharePoint.
- **Extração de dados**: leitura de bancos relacionais, APIs, arquivos e SharePoint.
- **Armazenamento de arquivos**: persistência dos dados extraídos em object storage.
- **Carga estruturada**: carregamento automático em banco de dados na camada `raw`.
- **Transformação analítica**: uso de DBT Core para criação das camadas `bronze`, `silver` e `gold`.
- **Disponibilização para consumo**: exposição da camada `gold` para ferramentas de BI e análise.
- **Versionamento**: controle de código, contratos de dados, DAGs, modelos DBT e documentação.
- **Separação ambiental**: isolamento claro entre desenvolvimento e produção.

## 🛠️ Stack Tecnológico

| Componente | Tecnologia | Propósito |
|-----------|-----------|----------|
| **Backend** | Python | Extração, validação, carga, integrações e leitura dos contratos YAML |
| **Orquestração** | Apache Airflow | Agendamento, execução e monitoramento dos pipelines |
| **Transformação** | DBT Core | Modelagem das camadas `bronze`, `silver` e `gold`, testes e documentação técnica |
| **Banco de Dados** | PostgreSQL | Camadas `raw`, `bronze`, `silver` e `gold` na versão inicial |
| **Object Storage** | MinIO em dev / S3, ADLS ou GCS em prod | Armazenamento dos arquivos extraídos |
| **Contratos** | YAML | Metadados de fonte, colunas, validações, extração e carga |
| **Validação** | Pydantic + Pandera | Validação estrutural dos contratos e validação tabular dos dados |
| **Containerização** | Docker Compose | Ambiente local reproduzível |
| **Versionamento** | Git | Controle de versão dos artefatos da plataforma |
| **CI/CD** | GitHub Actions ou GitLab CI | Lint, testes, validação de DAGs, `dbt compile`, `dbt test` e deploy futuro |
| **Segredos** | Airflow Connections, `.env` local e Secrets Manager em prod | Resolução de credenciais sem versionar senhas, tokens ou chaves |

## 📁 Estrutura Prevista do Projeto

```text
penna_data_platform/
├── airflow/                      # Apache Airflow
│   ├── dags/                     # DAG definitions
│   ├── plugins/                  # Custom operators & sensors
│   ├── config/                   # Airflow configuration
│   └── logs/                     # Execution logs (gitignored)
│
├── src/penna_data_platform/      # Pacote Python principal
│   ├── extractors/               # Extratores orientados por contrato
│   ├── loaders/                  # Carga para a camada raw
│   ├── validators/               # Validadores de contratos, fontes, dados e destino
│   ├── storage/                  # Interface comum de object storage
│   ├── credentials/              # Resolução de credenciais
│   ├── metadata/                 # Metadados operacionais
│   ├── db/                       # Utilitários de banco de dados
│   └── common/                   # Configurações, logs, exceções e helpers
│
├── dbt_transformations/          # Transformações DBT
│   ├── models/
│   │   ├── bronze/               # Referências ou staging da camada raw
│   │   ├── silver/               # Dados limpos e normalizados
│   │   └── gold/                 # Dados de negócio finais
│   ├── macros/                   # Macros reutilizáveis
│   ├── seeds/                    # Dados estáticos
│   ├── snapshots/                # Snapshots DBT, quando aplicável
│   ├── tests/                    # Testes de dados
│   └── dbt_project.yml           # Configuração DBT
│
├── data_contract/                # Contratos de dados organizados por fonte
│   ├── example_postgres_database/
│   ├── example_sharepoint_folder_1/
│   └── example_public_api/
│
├── tests/                        # Testes da plataforma
│   ├── unit/
│   ├── integration/
│   └── contracts/
│
├── infra/                        # Infraestrutura e configuração de ambientes
│   ├── docker/
│   ├── dev/
│   └── prod/
│
├── scripts/                      # Scripts auxiliares de desenvolvimento e automação
├── docs/                         # Documentação técnica
├── docker-compose.yml            # Orquestração local
├── .env.example                  # Variáveis de ambiente em template
├── .gitignore
├── pyproject.toml                # Configuração Python futura
├── readme.md                     # Este arquivo
└── requirements.txt              # Dependências Python
```

## 🧱 Arquitetura

A plataforma é orientada por contratos YAML. A ideia central é que novas tabelas, arquivos ou endpoints sejam adicionados principalmente por configuração, sem criar scripts específicos para cada origem.

O Airflow deve orquestrar as etapas, mas a lógica principal deve ficar no pacote `src/penna_data_platform/`. Os DAGs devem ser simples e chamar funções reutilizáveis da plataforma.

O PostgreSQL é o banco inicial para as camadas `raw`, `bronze`, `silver` e `gold`. A estrutura deve permitir evolução futura para bancos analíticos ou plataformas cloud, como Snowflake, BigQuery, Redshift ou Databricks.

O object storage é a camada de arquivos extraídos. Em desenvolvimento, o provedor previsto é MinIO. Em produção, a plataforma deve poder usar S3, Azure Blob Storage, Azure Data Lake Storage, Google Cloud Storage ou solução equivalente.

### Responsabilidades dos componentes

| Componente | Responsabilidades |
|------------|-------------------|
| **Airflow** | Agendar execuções, orquestrar extrações, validações e cargas na camada `raw`, executar comandos DBT, monitorar status das rotinas e usar Airflow Connections no ambiente de desenvolvimento |
| **DBT Core** | Criar modelos `bronze`, `silver` e `gold`, executar testes de dados, gerar documentação técnica dos modelos e manter a linhagem lógica das transformações |
| **PostgreSQL** | Servir como banco inicial das camadas `raw`, `bronze`, `silver` e `gold`, tanto no desenvolvimento local quanto na primeira versão produtiva |
| **Object Storage** | Guardar os arquivos extraídos antes da carga, permitindo auditoria, reprocessamento e separação entre arquivos e tabelas carregadas |
| **YAML** | Declarar metadados da fonte, nomes de colunas na origem, nomes padronizados na plataforma, tipificação, regras de validação, extração e carga |

## 📄 Contratos YAML

Os contratos YAML são o mecanismo central para tornar a plataforma modular e reaproveitável. Eles descrevem dados e regras, mas **não** armazenam senhas, tokens ou chaves de acesso.

Um contrato deve informar:

- Onde buscar os dados.
- Como selecionar os dados.
- Quais colunas extrair.
- Como renomear colunas.
- Como tipar os dados.
- Como validar os dados.
- Onde carregar os dados na camada `raw`.
- Quais configurações de extração e carga devem ser usadas.

A pasta `data_contract/` deve ser organizada por conexão ou fonte específica, e não por tipo de tecnologia:

```text
data_contract/
├── example_postgres_database/
│   ├── customers.yml
│   ├── orders.yml
│   └── products.yml
│
├── example_sharepoint_folder_1/
│   ├── budget_file.yml
│   └── sales_forecast_file.yml
│
└── example_public_api/
    └── invoices_endpoint.yml
```

Essa organização mantém juntas as regras, frequências, owners, tabelas, arquivos e endpoints de uma mesma origem.

### Exemplo para banco de dados

```yaml
dataset: customers

source:
  connection_id: example_postgres_database
  type: database
  schema: public
  table: customers

extraction:
  mode: full
  where: "active = true"

target:
  schema: raw
  table: raw_customers

columns:
  - name: customer_id
    source_name: customer_id
    data_type: integer
    nullable: false
    primary_key: true

  - name: customer_name
    source_name: customer_name
    data_type: string
    nullable: false

  - name: created_at
    source_name: created_at
    data_type: timestamp
    nullable: false
```

A partir desse contrato, a plataforma pode montar uma query como:

```sql
select
  customer_id,
  customer_name,
  created_at
from public.customers
where active = true
```

Os aliases e nomes padronizados declarados em `name` devem ser aplicados na
camada `bronze` do dbt, não na extração para `raw`.

### Exemplo para Excel no SharePoint

```yaml
dataset: budget_file

source:
  connection_id: example_sharepoint_folder_1
  type: sharepoint_excel
  file_path: "/Financeiro/Budget.xlsx"
  sheet_name: "Budget"
  header_row: 1

target:
  schema: raw
  table: raw_budget

columns:
  - name: cost_center
    source_name: Centro de Custo
    data_type: string
    nullable: false

  - name: budget_amount
    source_name: Valor
    data_type: decimal
    nullable: false
```

## 🧩 Núcleo Python

O pacote `src/penna_data_platform/` concentra a lógica reutilizável da plataforma. A regra principal é: os DAGs do Airflow orquestram; o código Python executa a lógica.

| Pasta | Responsabilidades |
|------|-------------------|
| `extractors/` | Extratores genéricos de tabelas, queries SQL, arquivos Excel no SharePoint e APIs, sempre orientados por contrato |
| `loaders/` | Leitura dos arquivos extraídos, criação ou validação de tabelas `raw`, carga no PostgreSQL e registro operacional |
| `validators/` | Validação do contrato YAML, da estrutura da fonte, dos dados extraídos e da tabela de destino |
| `storage/` | Interface comum para salvar, ler, listar arquivos e gerar caminhos em MinIO, S3, ADLS ou GCS |
| `credentials/` | Busca de credenciais em Airflow Connections, variáveis de ambiente locais ou Secrets Manager em produção |
| `metadata/` | Registro de fonte, contrato, versão, datas, caminho salvo, quantidade de linhas, checksum, status e erros |
| `db/` | Criação de engines SQLAlchemy, mapeamento de tipos YAML para PostgreSQL, DDL de tabelas `raw` e validações de schemas |
| `common/` | Configurações, logs, exceções, constantes e helpers pequenos |

Os validadores devem cobrir pelo menos:

- `contract_validator.py`: valida estrutura do YAML, campos obrigatórios, tipos aceitos e regras de extração/carga, preferencialmente com `pydantic`.
- `source_schema_validator.py`: valida se a origem contém as colunas declaradas no contrato.
- `dataframe_validator.py`: valida colunas, tipos, nulidade, mínimos, máximos, regex, enumerações e unicidade, preferencialmente com `pandera`.
- `target_schema_validator.py`: valida se a tabela `raw` existe e está compatível com o contrato.

Exemplo de uso esperado:

```python
contract = load_contract("data_contract/example_postgres_database/customers.yml")
validate_contract(contract)
validate_source_schema(contract)
extract_result = extract_from_contract(contract)
validate_dataframe(extract_result.dataframe, contract)
save_extracted_file(extract_result, contract)
load_to_raw(extract_result, contract)
```

Com esse desenho, adicionar uma nova tabela ou arquivo deve exigir, na maior parte dos casos, apenas a criação de um novo YAML.

## 🔁 Fluxo Operacional

Fluxo proposto para uma extração estruturada:

1. Airflow inicia a DAG.
2. A DAG localiza o contrato YAML.
3. O contrato YAML é validado.
4. A estrutura da fonte é validada.
5. Os dados são extraídos usando as colunas e regras do YAML.
6. O arquivo extraído é salvo no object storage.
7. Os dados extraídos são validados.
8. A tabela `raw` é criada ou validada.
9. Os dados são carregados na camada `raw`.
10. Metadados da execução são registrados.
11. DBT executa os modelos `bronze`, `silver` e `gold`.
12. A camada `gold` fica disponível para BI.

## 🧾 Nomenclatura das Camadas

A camada `raw` mantém os nomes de campos vindos da origem e deve receber apenas
as colunas declaradas no YAML. A camada `bronze`, criada pelo dbt, lê a `raw` e
faz apenas padronizações simples: renomear campos, converter tipos, normalizar
maiúsculas/minúsculas, remover espaços e aplicar pequenas regras de limpeza. A
camada `bronze` não deve fazer joins.

Regras iniciais para campos padronizados:

- Use `snake_case` em minúsculas.
- Chaves primárias e estrangeiras devem terminar com `_id`.
- Campos booleanos devem começar com `is_`, `has_` ou outro prefixo verbal claro.
- Campos de data devem terminar com `_date`.
- Campos de timestamp devem terminar com `_at`.
- Códigos devem terminar com `_code`.
- Status devem terminar com `_status`.
- Valores monetários agregados ou descontos devem terminar com `_amount`.

A camada `silver`, também criada pelo dbt, pode fazer joins, deduplicações,
tratamentos mais complexos e aplicação de regras de negócio.

## 🌎 Separação Entre Desenvolvimento e Produção

A separação entre ambientes deve ocorrer em três níveis principais: armazenamento de arquivos, banco de dados e credenciais.

### Object Storage

| Ambiente | Provedor | Bucket |
|----------|----------|--------|
| Desenvolvimento | MinIO | `penna-data-platform-dev` |
| Produção | S3, ADLS, GCS ou equivalente | `penna-data-platform-prod` |

Dev e prod não devem compartilhar bucket.

Exemplos de caminhos:

```text
s3://penna-data-platform-dev/raw-files/source_name/dataset_name/extracted_at=2026-06-02/
s3://penna-data-platform-prod/raw-files/source_name/dataset_name/extracted_at=2026-06-02/
```

### Banco de Dados

| Ambiente | Database | Schemas |
|----------|----------|---------|
| Desenvolvimento | `penna_data_platform_dev` | `raw`, `bronze`, `silver`, `gold` |
| Produção | `penna_data_platform_prod` | `raw`, `bronze`, `silver`, `gold` |

Dev e prod não devem compartilhar database. A separação somente por schema dentro do mesmo database deve ser evitada.

### DBT

O código DBT deve ser o mesmo, mas os targets, conexões, databases e schemas devem ser diferentes:

```text
dev:
  target: dev

prod:
  target: prod
```

### Airflow

Em desenvolvimento, o Airflow local deve apontar para MinIO e PostgreSQL dev. Em produção, o Airflow produtivo deve apontar para storage produtivo, banco produtivo e Secrets Manager.

Dev e prod não devem compartilhar Airflow Connections nem credenciais.

## 🚀 Quick Start

### Pré-requisitos

- Docker (v20.10+)
- Docker Compose (v1.29+)
- Git
- Python 3.9+ para desenvolvimento local

### Instalação e Setup

1. **Clone o repositório**
   ```bash
   git clone https://github.com/seu-usuario/penna_data_platform.git
   cd penna_data_platform
   ```

2. **Configure variáveis de ambiente**
   ```bash
   cp .env.example .env
   # Edite .env conforme necessário.
   ```

3. **Execute o setup inicial**
   ```bash
   ./scripts/setup-local.sh
   ```

4. **Inicie o ambiente local completo**
   ```bash
   docker compose --profile local-dwh --profile local-storage up -d
   ```

5. **Ou use DWH/storage externos**
   ```bash
   # Edite .env para apontar DWH_POSTGRES_* e AWS_* para servicos externos.
   docker compose up -d
   ```

6. **Aguarde a inicialização**
   - Airflow UI: http://localhost:8080
   - MinIO UI local: http://localhost:9001
   - DWH PostgreSQL local: localhost:5432
   - PostgreSQL de metadados do Airflow: localhost:5433

7. **Teste a conexão com o DWH local**
   ```bash
   docker compose exec dwh-postgres psql -U postgres -d penna_data_platform -c "SELECT 1;"
   ```

8. **Execute a configuração do DWH**
   ```bash
   docker compose exec airflow-webserver airflow dags unpause setup_data_platform_environment
   docker compose exec airflow-webserver airflow dags trigger setup_data_platform_environment
   ```

## 🐳 Docker Compose

### Serviços Incluídos

- **airflow-webserver**, **airflow-scheduler**, **airflow-triggerer** e **airflow-init**: orquestração.
- **airflow-postgres**: banco exclusivo para metadados do Airflow.
- **setup_data_platform_environment**: DAG que executa `infra/postgres/init.sql` no DWH local ou externo.
- **dwh-postgres**: DWH local opcional para `raw`, `bronze`, `silver` e `gold` (`--profile local-dwh`).
- **minio** e **minio-init**: object storage local opcional compatível com S3 (`--profile local-storage`).

### Comandos Úteis

```bash
# Iniciar usando DWH/storage externos configurados no .env
docker compose up -d

# Iniciar DWH externo, mas storage local
docker compose --profile local-storage up -d

# Iniciar DWH externo, mas storage local e com SQL Server de exemplo
docker compose --profile local-storage -f docker-compose.yml -f local_examples/docker-compose.examples.yml up -d

# Iniciar ambiente local completo (sem utilizar o banco externo e storage externo)
docker compose --profile local-dwh --profile local-storage up -d

# Iniciar serviços com exemplos locais ignorados pelo Git
docker compose --profile local-dwh --profile local-storage -f docker-compose.yml -f local_examples/docker-compose.examples.yml up -d

# Ver logs
docker compose logs -f airflow-webserver
docker compose logs -f airflow-scheduler

# Executar setup do DWH
docker compose exec airflow-webserver airflow dags unpause setup_data_platform_environment
docker compose exec airflow-webserver airflow dags trigger setup_data_platform_environment

# Parar serviços
docker compose down

# Limpar volumes (CUIDADO! Deleta dados)
docker compose down -v

# Executar comando no container
docker compose exec airflow-webserver bash
docker compose exec dwh-postgres psql -U postgres
```

## 🔧 Desenvolvimento

### Ambiente Virtual Python

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar (Linux/Mac)
source venv/bin/activate

# Ativar (Windows)
venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt
```

### Executar Testes

```bash
# Testes unitários
pytest tests/unit/

# Testes de integração
pytest tests/integration/

# Testes de contratos
pytest tests/contracts/

# Todos os testes com cobertura
pytest --cov=src tests/
```

### Scripts

A pasta `scripts/` contém comandos auxiliares para desenvolvimento, bootstrap e automação. Esses scripts não devem concentrar a lógica principal da plataforma; eles devem chamar funções e classes existentes em `src/penna_data_platform/`.

Exemplos previstos:

```text
scripts/
├── init_dev.sh
├── validate_contracts.py
├── create_raw_table.py
├── run_dbt_compile.sh
└── seed_sample_data.py
```

### Infraestrutura

A pasta `infra/` guarda definições de infraestrutura e configuração de ambientes:

- `infra/docker/`: Dockerfiles customizados, configurações base do Airflow e configurações base do DBT.
- `infra/dev/`: configurações locais, serviços usados com Docker Compose, variáveis de desenvolvimento, MinIO e PostgreSQL local/dev.
- `infra/prod/`: configurações futuras de produção, como Terraform, Helm charts, buckets, bancos, permissões, roles, integrações cloud e Secrets Manager.

### CI/CD

As validações futuras de CI/CD devem cobrir:

- Lint do código Python.
- Testes unitários.
- Testes de contratos.
- `dbt compile`.
- `dbt test`.
- Validação de DAGs do Airflow.
- Deploy para produção.

## 🔐 Segurança

- Nunca versione `.env` com credenciais reais.
- Use `.env.example` como template local.
- Credenciais não devem ser armazenadas nos contratos YAML.
- Em desenvolvimento, use Airflow Connections e variáveis de ambiente locais.
- Em produção, use AWS Secrets Manager, Azure Key Vault, GCP Secret Manager, HashiCorp Vault ou solução equivalente.
- Altere senhas padrão de desenvolvimento antes de qualquer uso produtivo.

## 📋 Fases de Implementação

O projeto é implementado em **7 fases principais**:

| Fase | Descrição | Duração |
|------|-----------|---------|
| 1 | Fundação e Infraestrutura | 2 semanas |
| 2 | Núcleo Python | 2 semanas |
| 3 | Extratores | 2 semanas |
| 4 | Validadores e Loaders | 2 semanas |
| 5 | Orquestração Airflow | 2 semanas |
| 6 | Transformação DBT | 2 semanas |
| 7 | Integração e Operacionalização | 2 semanas |

Ver [Roadmap](docs/roadmap.md) para detalhes completos.

## 🧭 Princípios de Arquitetura

- Código reutilizável.
- DAGs simples.
- Contratos YAML como configuração declarativa.
- Separação entre extração, validação, armazenamento, carga e transformação.
- Nenhuma credencial versionada.
- Ambientes dev e prod completamente separados.
- DBT responsável pelas transformações analíticas a partir da camada `raw`.
- Airflow responsável pela orquestração.
- Object storage como camada de arquivos extraídos.
- Schema `raw` como primeira camada carregada e rastreável.
- Camada `bronze` como primeira camada padronizada pelo dbt, sem joins.
- Camada `gold` como camada de consumo para BI.

## 📚 Documentação

- **[Definições Iniciais](docs/initial_definition.md)** - Documento de origem das definições consolidadas neste README.
- **[Roadmap](docs/roadmap.md)** - Plano de implementação.
- **[Requisitos](docs/requirements.md)** - Requisitos funcionais e técnicos.
- **[Docker Compose Dev](docs/docker_compose_dev.md)** - Ambiente local com Docker Compose.

## 📊 Próximos Passos

1. Implementar Fase 1: fundação e infraestrutura.
2. Criar estrutura base do pacote Python.
3. Implementar primeiros extratores orientados por contrato.
4. Adicionar validadores e loaders.
5. Orquestrar os fluxos com Airflow.
6. Adicionar transformações com DBT.
7. Implementar validações de CI/CD.

## 📝 Licença

Este projeto está licenciado sob a MIT License - veja o arquivo LICENSE para detalhes.

## 👥 Contribuidores

- Penna (criador)

## 📞 Suporte

Para dúvidas ou problemas:

1. Consulte a [Documentação](docs/).
2. Abra uma Issue no GitHub.
3. Verifique a documentação de troubleshooting, quando disponível.

---

**Status do Projeto**: 🚧 Em Desenvolvimento (Fase 1)

Última atualização: Junho 2026
