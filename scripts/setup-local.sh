#!/bin/bash

# ============================================================================
# Penna Data Platform - Local Setup Script
# ============================================================================
# Este script configura o ambiente local para desenvolvimento

set -e

echo "🚀 Iniciando setup da Penna Data Platform..."

# Cores para output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ============================================================================
# Verificar pré-requisitos
# ============================================================================

echo -e "${BLUE}📋 Verificando pré-requisitos...${NC}"

# Verificar Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker não encontrado. Por favor, instale Docker."
    exit 1
fi
echo -e "${GREEN}✓${NC} Docker está instalado"

# Verificar Docker Compose
if docker compose version &> /dev/null; then
    COMPOSE_CMD="docker compose"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_CMD="docker-compose"
else
    echo "❌ Docker Compose não encontrado. Por favor, instale Docker Compose."
    exit 1
fi
echo -e "${GREEN}✓${NC} Docker Compose está instalado"

# Verificar Git
if ! command -v git &> /dev/null; then
    echo "❌ Git não encontrado. Por favor, instale Git."
    exit 1
fi
echo -e "${GREEN}✓${NC} Git está instalado"

# ============================================================================
# Criar arquivo .env se não existir
# ============================================================================

echo -e "${BLUE}⚙️  Configurando variáveis de ambiente...${NC}"

if [ ! -f .env ]; then
    echo "Criando arquivo .env a partir de .env.example"
    cp .env.example .env
    echo -e "${GREEN}✓${NC} Arquivo .env criado"
else
    echo -e "${GREEN}✓${NC} Arquivo .env já existe"
fi

# ============================================================================
# Criar estrutura Python se não existir
# ============================================================================

echo -e "${BLUE}🐍 Configurando estrutura Python...${NC}"

# Criar __init__.py em src/penna_data_platform se não existir
if [ ! -f src/penna_data_platform/__init__.py ]; then
    touch src/penna_data_platform/__init__.py
    echo -e "${GREEN}✓${NC} Pacote Python inicializado"
fi

# ============================================================================
# Configurar Git (se não estiver configurado)
# ============================================================================

echo -e "${BLUE}🔧 Configurando Git...${NC}"

if [ ! -d .git ]; then
    echo "Inicializando repositório Git"
    git init
fi


# ============================================================================
# Exibir próximos passos
# ============================================================================

echo ""
echo -e "${GREEN}================================${NC}"
echo -e "${GREEN}✓ Setup concluído com sucesso!${NC}"
echo -e "${GREEN}================================${NC}"
echo ""
echo "Próximos passos:"
echo ""
echo "1. Edite .env se necessário com suas credenciais"
echo ""
echo "2. Inicie o ambiente local completo:"
echo -e "   ${BLUE}${COMPOSE_CMD} --profile local-dwh --profile local-storage up -d${NC}"
echo ""
echo "3. Se for usar DWH/storage externos, edite .env e suba apenas os serviços base:"
echo -e "   ${BLUE}${COMPOSE_CMD} up -d${NC}"
echo ""
echo "4. Aguarde 2-3 minutos pela inicialização"
echo ""
echo "5. Verifique o status:"
echo -e "   ${BLUE}${COMPOSE_CMD} ps${NC}"
echo ""
echo "6. Acesse as interfaces:"
echo -e "   - Airflow: ${BLUE}http://localhost:8080${NC} (admin/admin)"
echo -e "   - MinIO local: ${BLUE}http://localhost:9001${NC} (minioadmin/minioadmin)"
echo -e "   - DWH PostgreSQL local: ${BLUE}localhost:5432${NC}"
echo -e "   - Airflow PostgreSQL local: ${BLUE}localhost:5433${NC}"
echo ""
echo "7. Teste a conexão com o DWH PostgreSQL local:"
echo -e "   ${BLUE}${COMPOSE_CMD} exec dwh-postgres psql -U postgres -d penna_data_platform -c \"SELECT 1;\"${NC}"
echo ""
echo "8. Execute a DAG de configuração do DWH:"
echo -e "   ${BLUE}${COMPOSE_CMD} exec airflow-webserver airflow dags unpause setup_data_platform_environment${NC}"
echo -e "   ${BLUE}${COMPOSE_CMD} exec airflow-webserver airflow dags trigger setup_data_platform_environment${NC}"
echo ""
echo "9. Veja logs do scheduler se a DAG não aparecer ou falhar:"
echo -e "   ${BLUE}${COMPOSE_CMD} logs airflow-scheduler${NC}"
echo ""
echo "Para mais detalhes, veja README.md"
echo ""
