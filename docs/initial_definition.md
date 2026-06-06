# Definições Iniciais da Plataforma de Dados

## Objetivo

Construir uma plataforma de dados, com funcionamento similar a uma plataforma moderna de integração e transformação de dados.

A solução deve permitir:

- Gestão de credenciais para bancos de dados, APIs e SharePoint.
- Extração de dados a partir de bancos, APIs e arquivos.
- Armazenamento dos arquivos extraídos em object storage.
- Carga dos dados extraídos em banco de dados na camada `bronze`.
- Transformação dos dados com DBT para criação das camadas `silver` e `gold`.
- Disponibilização da camada `gold` para ferramentas de BI.
- Separação clara entre ambientes de desenvolvimento e produção.
- Versionamento de código, contratos de dados, DAGs e modelos DBT.

## Tecnologias Definidas

### Python

Será a base da lógica da plataforma, incluindo:

- Extratores.
- Loaders.
- Validações.
- Integrações com bancos de dados.
- Integrações com APIs.
- Integrações com SharePoint.
- Manipulação de dados tabulares.
- Leitura e interpretação dos contratos YAML.

Bibliotecas principais:

- `pydantic`: validação estrutural dos contratos YAML.
- `pandera`: validação de dados tabulares extraídos.
- `pandas`: manipulação de dados e apoio na extração/carga.

### Apache Airflow

Será usado para orquestração dos pipelines.

Responsabilidades:

- Agendar execuções.
- Orquestrar extrações.
- Orquestrar validações.
- Orquestrar cargas na camada `bronze`.
- Executar comandos DBT.
- Monitorar status das rotinas.
- Utilizar conexões configuradas no próprio Airflow para ambiente de desenvolvimento.

Os DAGs devem ser simples. A lógica principal deve ficar no pacote Python da plataforma.

### DBT Core

Será usado para transformação dos dados.

Responsabilidades:

- Criar modelos da camada `silver`.
- Criar modelos da camada `gold`.
- Executar testes de dados.
- Gerar documentação técnica dos modelos.
- Manter linhagem lógica das transformações.

### PostgreSQL

Será o banco inicial da plataforma.

Uso previsto:

- Camada `bronze`.
- Camada `silver`.
- Camada `gold`.
- Desenvolvimento local.
- Primeira versão produtiva.

A estrutura deve permitir evolução futura para bancos analíticos ou plataformas cloud, como Snowflake, BigQuery, Redshift ou Databricks.

### Object Storage

Será a camada de armazenamento dos arquivos extraídos.

Ambiente de desenvolvimento:

- MinIO, por ser compatível com S3 e fácil de executar localmente via Docker Compose.

Ambiente de produção:

- AWS S3, Azure Blob Storage, Azure Data Lake Storage, Google Cloud Storage ou outro provedor equivalente.

### YAML

Os arquivos YAML serão usados como contratos de dados.

Eles devem conter:

- Metadados da fonte.
- Colunas esperadas.
- Nome das colunas na origem.
- Nome padronizado das colunas na plataforma.
- Tipificação esperada.
- Regras de validação.
- Configurações de extração.
- Configurações de carga.

Credenciais não devem ser armazenadas nos YAMLs.

### Docker Compose

Será usado para ambiente local reproduzível.

Serviços esperados:

- Airflow.
- PostgreSQL.
- MinIO.
- Eventuais serviços auxiliares de desenvolvimento.

### Git

Será usado para versionar:

- Código Python.
- DAGs do Airflow.
- Contratos YAML.
- Modelos DBT.
- Configurações de infraestrutura.
- Documentação técnica.

### CI/CD

Poderá ser implementado com GitHub Actions ou GitLab CI.

Validações futuras:

- Lint do código Python.
- Testes unitários.
- Testes de contratos.
- `dbt compile`.
- `dbt test`.
- Validação de DAGs do Airflow.
- Deploy para produção.

### Secrets Manager

Ambiente de desenvolvimento:

- Airflow Connections.
- Arquivo `.env` local não versionado.

Ambiente de produção:

- AWS Secrets Manager, Azure Key Vault, GCP Secret Manager, HashiCorp Vault ou solução equivalente.

## Estrutura de Pastas Proposta

```text
penna_data_platform/
├── airflow/
│   ├── dags/
│   ├── plugins/
│   └── config/
│
├── data_contract/
│   ├── example_postgres_database/
│   ├── example_sharepoint_folder_1/
│   └── example_public_api/
│
├── src/
│   └── penna_data_platform/
│       ├── extractors/
│       ├── loaders/
│       ├── validators/
│       ├── storage/
│       ├── credentials/
│       ├── metadata/
│       ├── db/
│       └── common/
│
├── dbt_transformations/
│   ├── models/
│   │   ├── bronze/
│   │   ├── silver/
│   │   └── gold/
│   ├── macros/
│   ├── seeds/
│   ├── snapshots/
│   └── tests/
│
├── infra/
│   ├── docker/
│   ├── dev/
│   └── prod/
│
├── tests/
│   ├── unit/
│   ├── integration/
│   └── contracts/
│
├── scripts/
├── docs/
├── .env.example
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

## Pasta `data_contract/`

A pasta `data_contract/` será organizada por conexão ou fonte específica, e não por tipo de tecnologia.

Exemplo:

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

Motivo:

- Cada fonte possui regras próprias.
- Cada fonte pode ter uma conexão diferente.
- Cada fonte pode ter tabelas, arquivos ou endpoints diferentes.
- Cada contrato pode ter frequência, owner, regras e metadados próprios.
- Fica mais simples versionar e localizar os contratos de uma origem específica.

Os arquivos dessa pasta descrevem dados e regras. Eles não armazenam senhas, tokens ou chaves de acesso.

## Pasta `src/penna_data_platform/`

Essa pasta será o núcleo reutilizável da plataforma.

A regra principal é: os DAGs do Airflow devem orquestrar; o código dentro de `src/penna_data_platform/` deve executar a lógica.

### `extractors/`

Contém extratores genéricos orientados por contrato.

Exemplos:

- Extrator genérico de tabelas de banco.
- Extrator genérico de queries SQL.
- Extrator genérico de arquivos Excel no SharePoint.
- Extrator genérico de APIs.

O objetivo é evitar scripts específicos para cada tabela ou arquivo.

Em vez de criar algo como:

```text
extract_customers.py
extract_orders.py
extract_products.py
```

A plataforma deve permitir:

```python
extract_from_contract("data_contract/example_postgres_database/customers.yml")
extract_from_contract("data_contract/example_postgres_database/orders.yml")
extract_from_contract("data_contract/example_sharepoint_folder_1/budget_file.yml")
```

### `loaders/`

Contém a lógica de carga dos dados.

Responsabilidades:

- Ler arquivos previamente extraídos no object storage.
- Criar ou validar tabelas da camada `bronze`.
- Carregar dados no PostgreSQL.
- Registrar informações operacionais da carga.

### `validators/`

Contém validações relacionadas aos contratos, fontes, dados extraídos e destino.

Essa pasta deve cobrir dois tipos principais de validação:

1. Validação do contrato YAML.
2. Validação dos dados e estruturas usando as regras do contrato YAML.

Subdivisão sugerida:

```text
validators/
├── contract_validator.py
├── source_schema_validator.py
├── dataframe_validator.py
└── target_schema_validator.py
```

`contract_validator.py`:

- Verifica se o YAML está escrito corretamente.
- Valida se campos obrigatórios existem.
- Valida se os tipos declarados no contrato são aceitos.
- Valida se regras de extração e carga estão bem formadas.
- Usa preferencialmente `pydantic`.

`source_schema_validator.py`:

- Verifica se a fonte original contém as colunas declaradas no contrato.
- Para banco de dados, pode consultar `information_schema`.
- Para Excel, pode validar o cabeçalho da planilha.
- Para API, pode validar a estrutura retornada.

`dataframe_validator.py`:

- Valida os dados extraídos.
- Confere colunas.
- Confere tipos.
- Confere nulidade.
- Confere regras como valores mínimos, máximos, regex, enumerações e unicidade.
- Usa preferencialmente `pandera`.

`target_schema_validator.py`:

- Verifica se a tabela criada na camada `bronze` está compatível com o contrato.
- Confere nomes de colunas.
- Confere tipos no banco.
- Confere existência da tabela.

### `storage/`

Contém a abstração para object storage.

Responsabilidades:

- Salvar arquivos extraídos.
- Ler arquivos extraídos.
- Listar arquivos.
- Gerar caminhos padronizados.
- Trabalhar com MinIO em desenvolvimento.
- Trabalhar com S3, ADLS ou GCS em produção.

O restante do código não deve depender diretamente de MinIO, S3, Azure ou GCP. Ele deve chamar uma interface comum de storage.

### `credentials/`

Contém a lógica de resolução de credenciais.

Responsabilidades:

- Buscar credenciais em Airflow Connections.
- Buscar variáveis de ambiente em desenvolvimento.
- Buscar segredos em Secrets Manager no ambiente produtivo.

Essa pasta não armazena credenciais. Ela apenas sabe onde buscar.

### `metadata/`

Contém a lógica de metadados operacionais da plataforma.

Exemplos de metadados:

- Fonte extraída.
- Contrato utilizado.
- Versão do contrato.
- Data/hora da extração.
- Caminho do arquivo salvo.
- Quantidade de linhas extraídas.
- Hash ou checksum do arquivo.
- Status da extração.
- Status da carga.
- Erros encontrados.

Essa camada ajuda em auditoria, rastreabilidade e reprocessamento.

### `db/`

Contém utilitários de banco de dados.

Responsabilidades:

- Criar engines SQLAlchemy.
- Mapear tipos do contrato YAML para tipos do PostgreSQL.
- Gerar DDL para tabelas `bronze`.
- Executar comandos SQL auxiliares.
- Validar existência de schemas e tabelas.

### `common/`

Contém código compartilhado.

Exemplos:

- Configurações.
- Logs.
- Exceções.
- Constantes.
- Helpers pequenos e reutilizáveis.

## Pasta `infra/`

Essa pasta guarda definições de infraestrutura e configuração de ambientes.

```text
infra/
├── docker/
├── dev/
└── prod/
```

### `infra/docker/`

Contém configurações reutilizáveis de containers.

Exemplos:

- Dockerfiles customizados.
- Configurações base do Airflow.
- Configurações base do DBT.

### `infra/dev/`

Contém configurações do ambiente de desenvolvimento.

Exemplos:

- Configurações locais.
- Serviços usados com Docker Compose.
- Variáveis específicas de desenvolvimento.
- Configuração do MinIO.
- Configuração do PostgreSQL local/dev.

### `infra/prod/`

Contém configurações futuras do ambiente produtivo.

Exemplos:

- Terraform.
- Helm charts.
- Configurações cloud.
- Definições de buckets.
- Definições de banco.
- Permissões e roles.
- Integrações com Secrets Manager.

## Pasta `scripts/`

Essa pasta contém comandos auxiliares para desenvolvimento, bootstrap e automação.

Exemplos:

```text
scripts/
├── init_dev.sh
├── validate_contracts.py
├── create_raw_table.py
├── run_dbt_compile.sh
└── seed_sample_data.py
```

Esses scripts não devem concentrar a lógica principal da plataforma. Eles devem chamar funções e classes existentes em `src/penna_data_platform/`.

## Contratos YAML

Os contratos YAML serão o mecanismo central para tornar a plataforma modular e reaproveitável.

Um contrato deve permitir que a plataforma saiba:

- Onde buscar os dados.
- Como selecionar os dados.
- Quais colunas extrair.
- Como renomear colunas.
- Como tipar os dados.
- Como validar os dados.
- Onde carregar os dados na camada `bronze`.

Exemplo conceitual para banco de dados:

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
  schema: bronze
  table: raw_customers

columns:
  - name: id
    source_name: customer_id
    data_type: integer
    nullable: false
    primary_key: true

  - name: name
    source_name: customer_name
    data_type: string
    nullable: false

  - name: created_at
    source_name: created_at
    data_type: timestamp
    nullable: false
```

A partir desse contrato, a plataforma pode montar uma query de extração:

```sql
select
  customer_id as id,
  customer_name as name,
  created_at as created_at
from public.customers
where active = true
```

Exemplo conceitual para Excel no SharePoint:

```yaml
dataset: budget_file

source:
  connection_id: example_sharepoint_folder_1
  type: sharepoint_excel
  file_path: "/Financeiro/Budget.xlsx"
  sheet_name: "Budget"
  header_row: 1

target:
  schema: bronze
  table: raw_budget

columns:
  - name: cost_center
    source_name: Centro de Custo
    data_type: string
    nullable: false

  - name: amount
    source_name: Valor
    data_type: decimal
    nullable: false
```

## Extração Genérica Orientada por Contrato

A plataforma deve priorizar reaproveitamento de código.

O objetivo é ter métodos genéricos que usam o contrato YAML para executar a extração.

Exemplo:

```python
contract = load_contract("data_contract/example_postgres_database/customers.yml")
validate_contract(contract)
validate_source_schema(contract)
extract_result = extract_from_contract(contract)
validate_dataframe(extract_result.dataframe, contract)
save_extracted_file(extract_result, contract)
load_to_bronze(extract_result, contract)
```

Com esse desenho, adicionar uma nova tabela ou arquivo deve exigir, na maior parte dos casos, apenas a criação de um novo YAML.

## Fluxo Operacional Proposto

Fluxo para uma extração estruturada:

```text
1. Airflow inicia a DAG.
2. A DAG localiza o contrato YAML.
3. O contrato YAML é validado.
4. A estrutura da fonte é validada.
5. Os dados são extraídos usando as colunas e regras do YAML.
6. O arquivo extraído é salvo no object storage.
7. Os dados extraídos são validados.
8. A tabela `bronze` é criada ou validada.
9. Os dados são carregados na camada `bronze`.
10. Metadados da execução são registrados.
11. DBT executa modelos `silver` e `gold`.
12. A camada `gold` fica disponível para BI.
```

## Separação Entre Desenvolvimento e Produção

A separação deve ocorrer em três níveis:

- Armazenamento de arquivos.
- Banco de dados.
- Credenciais.

### Object Storage

Ambiente de desenvolvimento:

```text
provider: MinIO
bucket: penna-data-platform-dev
```

Ambiente de produção:

```text
provider: S3 / ADLS / GCS
bucket: penna-data-platform-prod
```

Regra:

- Dev e prod não devem compartilhar bucket.

Exemplo de caminhos:

```text
s3://penna-data-platform-dev/raw-files/source_name/dataset_name/extracted_at=2026-06-02/
s3://penna-data-platform-prod/raw-files/source_name/dataset_name/extracted_at=2026-06-02/
```

### Banco de Dados

Ambiente de desenvolvimento:

```text
database: penna_data_platform_dev
schemas:
  - bronze
  - silver
  - gold
```

Ambiente de produção:

```text
database: penna_data_platform_prod
schemas:
  - bronze
  - silver
  - gold
```

Regra:

- Dev e prod não devem compartilhar database.
- A separação somente por schema no mesmo database deve ser evitada.

### DBT

O DBT deve usar targets separados.

```text
dev:
  target: dev

prod:
  target: prod
```

O código DBT é o mesmo, mas as conexões, databases e schemas são diferentes.

### Airflow

Ambiente de desenvolvimento:

- Airflow local.
- Connections apontando para MinIO.
- Connections apontando para PostgreSQL dev.

Ambiente de produção:

- Airflow produtivo.
- Connections apontando para storage produtivo.
- Connections apontando para banco produtivo.
- Integração com Secrets Manager.

Regra:

- Dev e prod não devem compartilhar Airflow Connections.
- Dev e prod não devem compartilhar credenciais.

## Princípios de Arquitetura

- Código reutilizável.
- DAGs simples.
- Contratos YAML como configuração declarativa.
- Separação entre extração, validação, armazenamento, carga e transformação.
- Nenhuma credencial versionada.
- Ambientes dev e prod completamente separados.
- DBT responsável pelas transformações analíticas.
- Airflow responsável pela orquestração.
- Object storage como camada de arquivos extraídos.
- Banco `bronze` como primeira camada carregada e rastreável.
- Camada `gold` como camada de consumo para BI.

