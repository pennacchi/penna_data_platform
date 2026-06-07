# Docker Compose - Guia de Uso

## Visao Geral

O `docker-compose.yml` separa o ambiente em tres grupos:

- **Airflow**: webserver, scheduler, triggerer e init.
- **Airflow PostgreSQL**: banco exclusivo para metadados do Airflow.
- **Servicos locais opcionais**: PostgreSQL DWH e MinIO.

O DWH usa os schemas `raw`, `bronze`, `silver`, `gold` e `metadata`. O arquivo
`infra/postgres/init.sql` e executado pela DAG
`setup_data_platform_environment`, tanto no DWH PostgreSQL local quanto em um
servico externo como Supabase, RDS ou Cloud SQL.

O MinIO local tambem e opcional. Voce pode usar S3 real ou outro storage
compativel com S3 ajustando as variaveis `AWS_*` e `PENNA_STORAGE_BUCKET`.

## Iniciando os Servicos

### 1. Preparacao Inicial

```bash
cp .env.example .env
```

Edite `.env` se quiser apontar o DWH ou o storage para servicos externos.

### 2. Subir Com DWH Externo

```bash
docker compose up -d
```

Use esse modo quando `DWH_POSTGRES_*` ou `PENNA_TARGET_POSTGRES_URI` apontam
para um banco externo. Esse comando inicia:

- `airflow-postgres`
- `airflow-init`
- `airflow-webserver`
- `airflow-scheduler`
- `airflow-triggerer`

### 3. Subir Com DWH Local

```bash
docker compose --profile local-dwh up -d
```

Use esse modo quando `DWH_POSTGRES_HOST=dwh-postgres`. Esse comando tambem
inicia `dwh-postgres`.

### 4. Subir Airflow Com MinIO Local

```bash
docker compose --profile local-storage up -d
```

Use esse modo quando o DWH ja for externo. Se o DWH tambem for local, use os
dois profiles juntos. Esse comando tambem inicia `minio` e `minio-init`.

### 5. Subir Tudo Local

```bash
docker compose --profile local-dwh --profile local-storage up -d
```

Use esse modo quando quiser o ambiente local completo.

### 6. Executar Configuracao do DWH

Depois que o Airflow estiver disponivel, execute a DAG de setup:

```bash
docker compose exec airflow-webserver airflow dags unpause setup_data_platform_environment
docker compose exec airflow-webserver airflow dags trigger setup_data_platform_environment
```

Essa DAG e idempotente e pode ser executada novamente quando `infra/postgres/init.sql`
for alterado.

## Acessando os Servicos

### Apache Airflow

```text
URL: http://localhost:8080
Usuario: admin
Senha: admin
```

### PostgreSQL DWH Local

Disponivel apenas com `--profile local-dwh`.

```text
Host: localhost
Porta: 5432
Database: penna_data_platform
User: postgres
Password: postgres
```

```bash
docker compose exec dwh-postgres psql -U postgres -d penna_data_platform
```

### PostgreSQL do Airflow

```text
Host: localhost
Porta: 5433
Database: airflow_db
User: airflow
Password: airflow
```

```bash
docker compose exec airflow-postgres psql -U airflow -d airflow_db
```

### MinIO Console

Disponivel apenas com `--profile local-storage`.

```text
URL: http://localhost:9001
Usuario: minioadmin
Senha: minioadmin
```

## Configurando Servicos Externos

### DWH Externo

No `.env`, aponte o alvo analitico para o servico externo:

```env
DWH_POSTGRES_HOST=db.example.supabase.co
DWH_POSTGRES_PORT=5432
DWH_POSTGRES_DB=postgres
DWH_POSTGRES_USER=postgres
DWH_POSTGRES_PASSWORD=sua-senha
DWH_POSTGRES_SSLMODE=prefer
```

Tambem e possivel usar uma URL completa para o codigo Python. O dbt continua
usando `DWH_POSTGRES_*`, entao mantenha essas variaveis preenchidas quando for
executar modelos dbt:

```env
PENNA_TARGET_POSTGRES_URI=postgresql+psycopg2://postgres:sua-senha@db.example.supabase.co:5432/postgres
```

Com DWH externo, suba os servicos base:

```bash
docker compose up -d
```

Depois de subir o Airflow, execute a DAG `setup_data_platform_environment` para
aplicar `infra/postgres/init.sql` no DWH externo.

### S3 Externo

Para AWS S3 real, deixe `AWS_S3_ENDPOINT_URL` vazio:

```env
PENNA_STORAGE_BUCKET=meu-bucket
AWS_ACCESS_KEY_ID=sua-chave
AWS_SECRET_ACCESS_KEY=sua-chave-secreta
AWS_S3_ENDPOINT_URL=
AWS_DEFAULT_REGION=us-east-1
```

Para storage S3-compativel, informe o endpoint:

```env
PENNA_STORAGE_BUCKET=meu-bucket
AWS_ACCESS_KEY_ID=sua-chave
AWS_SECRET_ACCESS_KEY=sua-chave-secreta
AWS_S3_ENDPOINT_URL=https://s3.compat.example.com
AWS_DEFAULT_REGION=us-east-1
```

## Comandos Uteis

```bash
# Ver status
docker compose ps

# Logs gerais
docker compose logs -f

# Logs de um servico especifico
docker compose logs -f airflow-webserver
docker compose logs -f airflow-scheduler
docker compose logs -f dwh-postgres
docker compose logs -f minio

# Executar setup do DWH
docker compose exec airflow-webserver airflow dags unpause setup_data_platform_environment
docker compose exec airflow-webserver airflow dags trigger setup_data_platform_environment

# Reiniciar Airflow
docker compose restart airflow-webserver airflow-scheduler airflow-triggerer

# Parar todos os servicos
docker compose down

# Remover volumes locais
docker compose down -v
```

## Troubleshooting

### DAGs falham ao acessar DWH

Confirme se voce subiu o DWH local:

```bash
docker compose --profile local-dwh ps dwh-postgres
```

Ou confirme se `DWH_POSTGRES_*`/`PENNA_TARGET_POSTGRES_URI` apontam para um
servico externo acessivel pelos containers.

Veja tambem os logs da DAG de setup:

```bash
docker compose logs airflow-scheduler
```

### DAGs falham ao salvar arquivos

Confirme se voce subiu o MinIO local:

```bash
docker compose --profile local-storage ps minio
```

Ou configure `PENNA_STORAGE_BUCKET`, `AWS_ACCESS_KEY_ID`,
`AWS_SECRET_ACCESS_KEY`, `AWS_S3_ENDPOINT_URL` e `AWS_DEFAULT_REGION` para o
storage externo.

### Porta ja em uso

Altere a porta no `.env`:

```env
AIRFLOW_WEBSERVER_PORT=8081
DWH_POSTGRES_PORT=5434
AIRFLOW_POSTGRES_PORT=5435
MINIO_PORT=9002
MINIO_CONSOLE_PORT=9003
```

## Variaveis Principais

```env
# Airflow metadata DB
AIRFLOW_POSTGRES_HOST=airflow-postgres
AIRFLOW_POSTGRES_PORT=5433
AIRFLOW_POSTGRES_DB=airflow_db
AIRFLOW_POSTGRES_USER=airflow
AIRFLOW_POSTGRES_PASSWORD=airflow

# DWH target
DWH_POSTGRES_HOST=dwh-postgres
DWH_POSTGRES_PORT=5432
DWH_POSTGRES_DB=penna_data_platform
DWH_POSTGRES_USER=postgres
DWH_POSTGRES_PASSWORD=postgres
DWH_POSTGRES_SSLMODE=prefer
PENNA_DWH_INIT_SQL_PATH=/app/infra/postgres/init.sql

# Object storage
PENNA_STORAGE_BUCKET=penna-platform
AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=minioadmin
AWS_S3_ENDPOINT_URL=http://minio:9000
AWS_DEFAULT_REGION=us-east-1
```
