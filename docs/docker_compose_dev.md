# Docker Compose - Guia de Uso

## 📋 Visão Geral

O arquivo `docker-compose.yml` orquestra todos os serviços necessários para o desenvolvimento local:

- **PostgreSQL**: Banco de dados principal (Bronze/Silver/Gold)
- **Apache Airflow**: Orquestração de pipelines
- **MinIO**: Object storage S3-compatible

## 🚀 Iniciando os Serviços

### 1. Preparação Inicial

```bash
# Clone o repositório
git clone https://github.com/seu-usuario/penna_data_platform.git
cd penna_data_platform

# Configure variáveis de ambiente
cp .env.example .env

# Edite .env se necessário (padrões dev funcionam sem mudanças)
```

### 2. Inicie os Serviços

```bash
# Primeiro build e inicialização (pode levar 5-10 minutos)
docker-compose up -d

# Verificar status dos serviços
docker-compose ps

# Ver logs em tempo real
docker-compose logs -f

# Ver logs de um serviço específico
docker-compose logs -f airflow-webserver
docker-compose logs -f postgres
docker-compose logs -f minio
```

## 🔍 Acessando os Serviços

### Apache Airflow

```
URL: http://localhost:8080
Usuário: admin
Senha: admin
```

### MinIO Console

```
URL: http://localhost:9001
Usuário: minioadmin
Senha: minioadmin
```

### PostgreSQL

```
Host: localhost
Port: 5432
Database: penna_data_platform
User: postgres
Password: postgres
```

Conectar via CLI:

```bash
docker-compose exec postgres psql -U postgres -d penna_data_platform
```

## 📊 Comandos Úteis

### Parar Serviços

```bash
# Parar todos os serviços (mantém volumes)
docker-compose down

# Parar e remover volumes (CUIDADO! Deleta dados)
docker-compose down -v

# Parar apenas alguns serviços
docker-compose stop airflow-webserver
```

### Reiniciar Serviços

```bash
# Reiniciar todos
docker-compose restart

# Reiniciar um serviço específico
docker-compose restart airflow-scheduler
docker-compose restart postgres
```

### Executar Comandos em Containers

```bash
# Acessar shell do Airflow
docker-compose exec airflow-webserver bash

# Acessar PostgreSQL
docker-compose exec postgres bash
docker-compose exec postgres psql -U postgres

# Listar buckets MinIO
docker-compose exec minio-init mc ls minio_local
```

### Limpar e Reconstruir

```bash
# Remove containers e images (mas mantém volumes)
docker-compose down

# Force rebuild de todas as imagens
docker-compose build --no-cache

# Remove tudo (containers, images, volumes, networks)
docker-compose down -v --remove-orphans

# Rebuild e reinicia
docker-compose build --no-cache && docker-compose up -d
```

## 🔧 Troubleshooting

### Airflow não inicia

```bash
# Verificar logs
docker-compose logs airflow-webserver

# Reinicializar banco de dados do Airflow
docker-compose down -v
docker-compose up -d postgres
# Aguarde postgres estar saudável
docker-compose up airflow-init
docker-compose up -d
```

### PostgreSQL não inicia

```bash
# Verificar logs
docker-compose logs postgres

# Remover volume e reconstruir
docker-compose down -v
docker-compose up -d postgres
```

### Porta já em uso

```bash
# Verificar qual processo está usando a porta
lsof -i :8080   # Linux/macOS
netstat -ano | findstr :8080  # Windows

# Liberar porta (cuidado!)
kill -9 <PID>

# Ou alterar porta no docker-compose.yml
# Mude "8080:8080" para "8081:8080"
```

### Memory Issues (Falta de Memória)

```bash
# Aumentar memória no Docker Desktop
# Settings → Resources → Memory: 6-8 GB

# Ou reduzir containers
# Remova airflow-triggerer do docker-compose.yml
```

### Volumes Poluídos

```bash
# Listar volumes
docker volume ls

# Remover volume específico
docker volume rm penna_data_platform_postgres_data
docker volume rm penna_data_platform_minio_data

# Remover todos os volumes não utilizados
docker volume prune
```

## 📈 Monitoramento

### Ver Recursos Utilizados

```bash
# Estatísticas em tempo real
docker stats

# Também em um container específico
docker stats penna_postgres
```

### Verificar Saúde dos Serviços

```bash
# Todos os serviços
docker-compose ps

# PostgreSQL
docker-compose exec postgres pg_isready -U postgres

# Airflow
curl -s http://localhost:8080/health | jq .

# MinIO
curl -s http://localhost:9000/minio/health/live
```

## 🔄 Atualizar Imagens

```bash
# Pull das versões mais recentes
docker-compose pull

# Rebuild das imagens locais (Airflow custom)
docker-compose build --no-cache

# Reiniciar com novas imagens
docker-compose down
docker-compose up -d
```

## 🧹 Limpeza Periódica

### Remover Imagens Não Utilizadas

```bash
# Prune de imagens não utilizadas
docker image prune -a

# Remover imagens específicas
docker rmi image-name
```

### Remover Containers Parados

```bash
docker container prune
```

### Limpeza Completa (CUIDADO!)

```bash
# Remove tudo não em uso
docker system prune -a --volumes

# Confirme com 'y'
```

## 📝 Configurações Customizadas

### Alterar Portas

No `docker-compose.yml`:

```yaml
postgres:
  ports:
    - "5433:5432"  # Altere a primeira número

airflow-webserver:
  ports:
    - "8081:8080"  # Altere a primeira número
```

### Alterar Credenciais

No `.env`:

```env
POSTGRES_PASSWORD=sua-senha-nova
MINIO_ROOT_PASSWORD=sua-senha-nova
```

Depois execute:

```bash
docker-compose down -v
docker-compose up -d
```

### Alterar Versões

No `docker-compose.yml`:

```yaml
postgres:
  image: postgres:16-alpine  # Versão mais recente

# Ou no Dockerfile.airflow
FROM apache/airflow:2.8.0-python3.11
```

## 🔗 Variáveis de Ambiente Importantes

Definidas em `.env`:

```env
# PostgreSQL
POSTGRES_HOST=postgres
POSTGRES_PORT=5432
POSTGRES_DB=penna_data_platform
POSTGRES_USER=postgres
POSTGRES_PASSWORD=postgres

# Airflow
AIRFLOW__CORE__EXECUTOR=LocalExecutor
AIRFLOW__WEBSERVER__SECRET_KEY=seu-secret-key
AIRFLOW__CORE__FERNET_KEY=seu-fernet-key

# MinIO
MINIO_ROOT_USER=minioadmin
MINIO_ROOT_PASSWORD=minioadmin
MINIO_BUCKET_NAME=penna-platform

# AWS / S3 Compatible
AWS_ACCESS_KEY_ID=minioadmin
AWS_SECRET_ACCESS_KEY=minioadmin
AWS_S3_ENDPOINT_URL=http://minio:9000
```

## 📚 Referências

- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Apache Airflow Documentation](https://airflow.apache.org/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [MinIO Documentation](https://docs.min.io/)

---

**Última atualização**: Junho 2026
