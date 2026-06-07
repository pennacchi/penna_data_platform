# Requisitos - Penna Data Platform

## 📋 Requisitos de Sistema

### Hardware Mínimo Recomendado

| Componente | Mínimo | Recomendado |
|-----------|--------|-------------|
| **CPU** | 2 cores | 4+ cores |
| **Memória RAM** | 4 GB | 8+ GB |
| **Espaço em Disco** | 20 GB | 50+ GB |

### Sistema Operacional

- **Linux**: Ubuntu 20.04+, Debian 10+, CentOS 7+
- **macOS**: 10.14+ (Intel ou Apple Silicon)
- **Windows**: Windows 10/11 com WSL2 (recomendado)

## 🐳 Requisitos de Docker

### Docker

- **Versão Mínima**: 20.10.0
- **Versão Recomendada**: 20.10.10+

```bash
# Verificar instalação
docker --version

# Exemplo de saída esperada
Docker version 20.10.17, build 100c701
```

**Instalação**:
- [Docker Desktop para macOS](https://docs.docker.com/desktop/install/mac-install/)
- [Docker Desktop para Windows](https://docs.docker.com/desktop/install/windows-install/)
- [Docker Engine para Linux](https://docs.docker.com/engine/install/)

### Docker Compose

- **Versão Mínima**: 1.29.0
- **Versão Recomendada**: 2.0+

```bash
# Verificar instalação
docker compose version

# Exemplo de saída esperada
Docker Compose version v2.17.0
```

**Instalação**:
- Docker Compose já está incluído em Docker Desktop (macOS e Windows)
- [Docker Compose para Linux](https://docs.docker.com/compose/install/linux/)

## 🔧 Requisitos de Software

### Git

- **Versão Mínima**: 2.25.0
- **Versão Recomendada**: 2.35+

```bash
# Verificar instalação
git --version

# Exemplo de saída esperada
git version 2.36.0
```

**Instalação**:
- [Git SCM](https://git-scm.com/)

### Python (Opcional - Para desenvolvimento local)

- **Versão Mínima**: 3.9
- **Versão Recomendada**: 3.11+

```bash
# Verificar instalação
python --version

# Exemplo de saída esperada
Python 3.11.0
```

**Instalação**:
- [Python.org](https://www.python.org/downloads/)
- Gerenciadores: `pyenv`, `conda`, `asdf`

## 📦 Requisitos de Rede

### Portas Necessárias

| Serviço | Porta | Descrição |
|---------|-------|-----------|
| Airflow WebServer | 8080 | Interface web do Airflow |
| PostgreSQL DWH local | 5432 | Banco analítico opcional |
| PostgreSQL Airflow | 5433 | Metadados do Airflow |
| MinIO API | 9000 | API S3-compatible opcional |
| MinIO Console | 9001 | Interface web do MinIO opcional |

**Nota**: Certifique-se de que estas portas não estão em uso por outros serviços.

### Conectividade

- Acesso à internet (para download de imagens Docker e dependências)
- Acesso local entre containers (automático com Docker)

## 🔒 Requisitos de Segurança

### Variáveis de Ambiente

- Arquivo `.env` **NUNCA** deve ser commitado
- Use `.env.example` como template
- Em produção, use Secrets Manager

### Credenciais Padrão (Desenvolvimento Apenas)

```
PostgreSQL DWH local:
  User: postgres
  Password: postgres

PostgreSQL Airflow:
  User: airflow
  Password: airflow

Airflow:
  User: admin
  Password: admin

MinIO:
  User: minioadmin
  Password: minioadmin
```

**⚠️ IMPORTANTE**: Altere todas as senhas padrão em ambientes de produção!

## 🚀 Verificação de Pré-requisitos

### Script de Validação

Execute o script abaixo para verificar se todos os requisitos estão instalados:

```bash
#!/bin/bash

echo "🔍 Verificando requisitos da Penna Data Platform..."
echo ""

# Docker
if command -v docker &> /dev/null; then
    echo "✓ Docker: $(docker --version)"
else
    echo "✗ Docker não encontrado"
fi

# Docker Compose
if docker compose version &> /dev/null; then
    echo "✓ Docker Compose: $(docker compose version)"
elif command -v docker-compose &> /dev/null; then
    echo "✓ Docker Compose: $(docker-compose --version)"
else
    echo "✗ Docker Compose não encontrado"
fi

# Git
if command -v git &> /dev/null; then
    echo "✓ Git: $(git --version)"
else
    echo "✗ Git não encontrado"
fi

# Python (opcional)
if command -v python3 &> /dev/null; then
    echo "✓ Python: $(python3 --version)"
else
    echo "⚠ Python não encontrado (opcional)"
fi

# Portas
echo ""
echo "📡 Verificando portas..."
for port in 8080 5432 5433 9000 9001; do
    if nc -z 127.0.0.1 $port 2>/dev/null; then
        echo "⚠ Porta $port está em uso"
    else
        echo "✓ Porta $port disponível"
    fi
done
```

## 🐳 Configuração do Docker

### Aumentar Limites de Memória (macOS/Windows)

Se receber erros de memória ao executar os containers:

1. Abra **Docker Desktop**
2. Vá para **Settings** → **Resources**
3. Aumente **Memory** para 6-8 GB
4. Aumente **Disk Image Size** se necessário

### Aumentar Limites de Arquivo Aberto (Linux)

```bash
# Verificar limite atual
ulimit -n

# Aumentar para 65536
ulimit -n 65536

# Para fazer permanente, adicione a ~/.bashrc ou ~/.zshrc:
echo "ulimit -n 65536" >> ~/.bashrc
source ~/.bashrc
```

## 📋 Checklist de Setup

Antes de executar `docker compose up`, verifique:

- [ ] Docker instalado e rodando
- [ ] Docker Compose instalado
- [ ] Git instalado
- [ ] Portas necessárias disponíveis: 8080 e 5433 para Airflow; 5432 para DWH local; 9000 e 9001 para MinIO local
- [ ] Arquivo `.env` criado a partir de `.env.example`
- [ ] Memória suficiente disponível (mínimo 4 GB)
- [ ] Conexão com internet estável

## 🔄 Upgrade de Versões

### Atualizar Versões de Serviços

Para usar versões mais recentes, edite `docker-compose.yml`:

```yaml
# PostgreSQL
dwh-postgres:
  image: postgres:16-alpine  # Alterar versão aqui

airflow-postgres:
  image: postgres:16-alpine  # Alterar versão aqui

# Airflow
airflow-webserver:
  build:
    dockerfile: infra/docker/Dockerfile.airflow
```

Depois, recrie os containers:

```bash
docker compose down -v
docker compose --profile local-dwh --profile local-storage up -d
```

## ❓ Troubleshooting

### Docker não inicia

```bash
# Reiniciar daemon Docker
sudo systemctl restart docker  # Linux
# ou abra Docker Desktop novamente (macOS/Windows)
```

### Permissão negada em arquivos

```bash
# Linux: Ajustar permissões
sudo chown -R $USER:$USER /path/to/project
```

### Out of Memory

```bash
# Aumentar memória no Docker Desktop
# ou limpar espaço em disco
docker system prune -a
```

### Portas em uso

```bash
# Encontrar processo usando porta
lsof -i :8080  # Linux/macOS
netstat -ano | findstr :8080  # Windows

# Liberar porta (matar processo) - use com cuidado!
kill -9 <PID>
```

## 📚 Referências

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [Apache Airflow Documentation](https://airflow.apache.org/docs/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
- [MinIO Documentation](https://docs.min.io/)

## 📞 Suporte

Para problemas com requisitos:

1. Consulte este arquivo
2. Verifique a [Documentação do Projeto](./README.md)
3. Abra uma Issue no GitHub
4. Consulte [TROUBLESHOOTING.md](./TROUBLESHOOTING.md)

---

**Última atualização**: Junho 2026
