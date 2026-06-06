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
if ! command -v docker-compose &> /dev/null; then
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
echo "2. Inicie os serviços:"
echo -e "   ${BLUE}docker-compose up -d${NC}"
echo ""
echo "3. Aguarde 2-3 minutos pela inicialização"
echo ""
echo "4. Verifique o status:"
echo -e "   ${BLUE}docker-compose ps${NC}"
echo ""
echo "5. Acesse as interfaces:"
echo -e "   - Airflow: ${BLUE}http://localhost:8080${NC} (admin/admin)"
echo -e "   - MinIO: ${BLUE}http://localhost:9001${NC} (minioadmin/minioadmin)"
echo -e "   - PostgreSQL: ${BLUE}localhost:5432${NC}"
echo ""
echo "6. Teste a conexão com PostgreSQL:"
echo -e "   ${BLUE}docker-compose exec postgres psql -U postgres -d penna_data_platform -c \"SELECT 1;\"${NC}"
echo ""
echo "Para mais detalhes, veja README.md"
echo ""
