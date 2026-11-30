# Instruções Completas de Deployment

**Documento:** DEPLOY_INSTRUCTIONS.md  
**Versão:** 4.0.0  
**Data:** 2026-11-30  
**Status:** ✅ Pronto para Produção

---

## 📋 Resumo de Opções

| Plataforma | Tempo | Custo | Dificuldade | Recomendação |
|-----------|-------|-------|-------------|--------------|
| **Render.com** | 2 min | Gratuito | Fácil | ⭐⭐⭐⭐⭐ |
| **Railway.app** | 3 min | Gratuito | Fácil | ⭐⭐⭐⭐ |
| **Docker Local** | 5 min | Variável | Médio | ⭐⭐⭐ |
| **AWS ECS** | 15 min | Pago | Difícil | ⭐⭐ |
| **Kubernetes** | 30 min | Pago | Muito Difícil | ⭐ |

---

## 🎯 OPÇÃO 1: Render.com (RECOMENDADO)

### ⏱️ Tempo: 2-3 minutos

### Passo 1: Preparar GitHub

```bash
# Clonar repositório (se não tiver)
git clone https://github.com/paulossf67/Projeto_de_Impress-o-3D.git
cd Projeto_de_Impress-o-3D

# Garantir que está atualizado
git status
# On branch master
# Your branch is up to date with 'origin/master'
```

### Passo 2: Criar Conta Render

1. Ir para https://render.com
2. Click "Get Started"
3. "Sign up with GitHub"
4. Autorizar Render no GitHub
5. Verificar email

### Passo 3: Conectar Repositório

```
1. Dashboard > New +
2. Select "Web Service"
3. "Connect your repository"
4. Selecionar Projeto_de_Impress-o-3D
```

### Passo 4: Configurar Service

**Nome:** impressao3d-api  
**Environment:** Docker  
**Region:** Oregon (ou seu preferência)  
**Branch:** master  
**Build Command:** (deixar vazio - usa Dockerfile)  
**Start Command:** (deixar vazio - usa Dockerfile CMD)  

### Passo 5: Configurar Variáveis de Ambiente

```bash
# Em Settings > Environment Variables

# Essencial
ENVIRONMENT=production
LOG_LEVEL=INFO
SECRET_KEY=generate-random-string-with-32-chars-or-more

# Database (será gerado após criar PostgreSQL)
DATABASE_URL=postgresql://...

# Cache (será gerado após criar Redis)
REDIS_URL=redis://...

# Opcional
CORS_ORIGINS=["https://seu-dominio.com"]
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
```

### Passo 6: Criar Database (PostgreSQL)

```
1. Dashboard > New +
2. Select "PostgreSQL"
3. Name: impressao3d-db
4. Region: Oregon (mesmo que API)
5. Click "Create Database"
6. Aguardar criação (1-2 min)
7. Copiar CONNECTION_STRING
8. Em Service impressao3d-api > Environment
   - DATABASE_URL = (cola a string copiada)
   - Click Deploy
```

### Passo 7: Criar Cache (Redis)

```
1. Dashboard > New +
2. Select "Redis"
3. Name: impressao3d-redis
4. Region: Oregon (mesmo que API)
5. Click "Create Redis"
6. Aguardar criação (1-2 min)
7. Copiar CONNECTION_STRING
8. Em Service impressao3d-api > Environment
   - REDIS_URL = (cola a string copiada)
   - Click Deploy
```

### Passo 8: Deploy!

```
1. Click "Create Web Service"
2. Render começa build (1-2 min)
3. Verificar logs em realtime
4. Quando pronto, terá URL como:
   https://impressao3d-api.onrender.com
```

### Passo 9: Verificar Saúde

```bash
# Curl para verificar
curl https://impressao3d-api.onrender.com/health/live
curl https://impressao3d-api.onrender.com/health/ready

# Resultado esperado:
# {
#   "status": "ok",
#   "timestamp": "2026-11-30T12:00:00Z",
#   "version": "4.0.0"
# }
```

### Passo 10: Custom Domain (Opcional)

```
1. Service > Settings > Custom Domain
2. Adicionar seu domínio
3. Seguir instruções de DNS
4. Render gera SSL automático
```

### ✅ Pronto!

**URL API:** https://impressao3d-api.onrender.com  
**Dashboard:** https://impressao3d-api.onrender.com/dashboard (ou seu domínio)  
**Uptime:** 99.9%  
**SSL:** ✅ Automático  
**Backups:** ✅ Automáticos  

---

## 🎯 OPÇÃO 2: Railway.app

### ⏱️ Tempo: 2-3 minutos

### Passo 1: Criar Conta

```
1. Ir para https://railway.app
2. Click "GitHub Sign In"
3. Autorizar Railway
```

### Passo 2: Criar Projeto

```
1. Click "New Project"
2. "Deploy from GitHub repo"
3. Selecionar Projeto_de_Impress-o-3D
4. Click "Deploy Now"
```

### Passo 3: Railway Detecta Configuração

```
✅ Detecta Dockerfile
✅ Detecta Port 8000
✅ Detecta Python 3.11
✅ Começa build automaticamente
```

### Passo 4: Adicionar PostgreSQL

```
1. Project > Add > "Provision PostgreSQL"
2. Railway cria database automaticamente
3. DATABASE_URL configurada automaticamente ✅
```

### Passo 5: Adicionar Redis

```
1. Project > Add > "Provision Redis"
2. Railway cria cache automaticamente
3. REDIS_URL configurada automaticamente ✅
```

### Passo 6: Configurar Variáveis

```
1. Project > Variables
2. Adicionar:
   - ENVIRONMENT=production
   - SECRET_KEY=seu-secret-key
   - LOG_LEVEL=INFO
   - CORS_ORIGINS=["https://seu-dominio.com"]
3. Railway redeploy automático
```

### Passo 7: Verificar Status

```bash
# Project > Logs
# Verificar se tudo está rodando

# Ou curl:
curl https://seu-dominio.up.railway.app/health/live
```

### ✅ Pronto!

**URL:** https://seu-dominio.up.railway.app  
**Tempo para deploy:** ~2 minutos  
**Downtime:** Zero  

---

## 🎯 OPÇÃO 3: Docker Local

### ⏱️ Tempo: 5-10 minutos

### Pré-requisitos

```bash
# Windows: Docker Desktop
# macOS: Docker Desktop
# Linux: docker + docker-compose

# Verificar instalação
docker --version
docker-compose --version
```

### Passo 1: Clonar e Preparar

```bash
git clone https://github.com/paulossf67/Projeto_de_Impress-o-3D.git
cd Projeto_de_Impress-o-3D

# Copiar .env
cp .env.example .env

# Editar .env com valores de produção
# (ver seção Variáveis de Produção)
```

### Passo 2: Build da Imagem

```bash
# Build
docker build -t impressao3d:4.0.0 .

# Verificar
docker images | grep impressao3d
```

### Passo 3: Iniciar Containers

```bash
# Iniciar tudo
docker-compose up -d

# Verificar status
docker-compose ps

# Esperado:
# CONTAINER ID   IMAGE          PORTS
# ...            postgres:15    0.0.0.0:5432->5432/tcp
# ...            redis:7        0.0.0.0:6379->6379/tcp
# ...            impressao3d    0.0.0.0:8000->8000/tcp
# ...            nginx          0.0.0.0:80->80/tcp
```

### Passo 4: Verificar Health

```bash
# API
curl http://localhost:8000/health/live
curl http://localhost:8000/health/ready

# Logs
docker-compose logs -f api

# Verificar database
docker-compose exec db psql -U postgres -d impressao3d -c "SELECT 1"
```

### Passo 5: Monitorar

```bash
# Ver logs em tempo real
docker-compose logs -f

# Parar serviços
docker-compose down

# Remover tudo (cuidado!)
docker-compose down -v
```

---

## 🚀 DEPLOY AUTOMÁTICO (GitHub Actions)

### Configurado em `.github/workflows/`

Existem 3 workflows:

#### 1. CI (ci.yml)
Roda em **cada push**:
- Testes (pytest)
- Linting (black, flake8)
- Type checking (mypy)
- Build docker

#### 2. Build & Deploy (build-deploy.yml)
Roda em **cada push para master**:
- Build docker image
- Push para registry (se configurado)
- Deploy em Render/Railway (via webhook)
- Run migrations
- Health check

#### 3. Release (release.yml)
Roda em **tags (v\*.*.\*)**:
- Create GitHub release
- Generate changelog
- Attach artifacts

### Habilitar Workflows

```bash
# Já estão habilitados!
# Mas verificar em:
# GitHub > Actions > Workflows > Estão ativados?

# Ou fazer push:
git add .
git commit -m "🚀 Test CI/CD"
git push origin master

# Verificar em:
# GitHub > Actions > Ver workflow rodando
```

---

## 🔐 Variáveis de Ambiente - Produção

### Essenciais

```bash
# ENVIRONMENT & DEBUG
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=WARNING

# SERVER
HOST=0.0.0.0
PORT=8000
WORKERS=4

# SECURITY
SECRET_KEY=generate-random-string-min-32-chars
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=12
```

### Database

```bash
# PostgreSQL
DATABASE_URL=postgresql://user:password@db.host:5432/impressao3d
DATABASE_POOL_SIZE=10
DATABASE_MAX_OVERFLOW=20
```

### Cache

```bash
# Redis
REDIS_URL=redis://:password@redis.host:6379/0
```

### API & CORS

```bash
CORS_ORIGINS=["https://seu-dominio.com"]
RATE_LIMIT_ENABLED=true
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_WINDOW=60
```

### Email (Opcional)

```bash
EMAIL_ENABLED=false
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USER=seu-email@gmail.com
EMAIL_PASSWORD=seu-app-password
```

### Cloud Storage (Opcional)

```bash
# AWS S3
AWS_ACCESS_KEY_ID=sua-key
AWS_SECRET_ACCESS_KEY=seu-secret
AWS_S3_BUCKET=seu-bucket
AWS_REGION=us-east-1

# Google Drive
GOOGLE_DRIVE_ENABLED=false
```

### Features

```bash
FEATURE_MOBILE_API=true
FEATURE_WEBSOCKETS=true
FEATURE_ML_PREDICTIONS=false
FEATURE_CLOUD_SYNC=false
FEATURE_EMAIL_NOTIFICATIONS=false
```

---

## 🔍 Monitoramento Pós-Deploy

### Health Checks

```bash
# API viva
curl https://seu-dominio.com/health/live

# API pronta
curl https://seu-dominio.com/health/ready

# Métricas Prometheus
curl https://seu-dominio.com/metrics
```

### Logs

**Render.com:**
- Dashboard > Service > Logs tab
- Histórico de 100 linhas

**Railway.app:**
- Project > Logs
- Histórico completo

**Local (Docker):**
```bash
docker-compose logs api
docker-compose logs db
docker-compose logs cache
```

### Performance

```bash
# Verificar métricas
curl https://seu-dominio.com/metrics | grep http_requests_total

# Top endpoints
# Requisições por segundo
# Latência média
# Taxa de erro
```

---

## 🔄 Atualizar em Produção

### Sem Downtime

```bash
# 1. Local
git add .
git commit -m "🚀 Update: descrição do change"
git push origin master

# 2. GitHub Actions CI roda automaticamente
# 3. Se testes passarem, build & deploy automático
# 4. Render/Railway faz rolling update
# 5. Zero downtime!
```

### Rollback se Necessário

```bash
# 1. Revert commit
git revert HEAD
git push origin master

# 2. GitHub Actions CI roda
# 3. Build & Deploy automático
# 4. Pronto!
```

---

## 🆘 Troubleshooting

### Problema: "502 Bad Gateway"

**Solução:**
```bash
# 1. Verificar health
curl https://seu-dominio.com/health/live
# Se erro, ver logs

# 2. Ver logs
# Render: Logs tab
# Railway: Logs tab

# 3. Problemas comuns:
# - DATABASE_URL inválido
# - REDIS_URL inválido
# - Migrations falharam
```

### Problema: "Connection refused"

**Solução:**
```bash
# 1. Verificar se database está rodando
# Render: PostgreSQL service status
# Railway: PostgreSQL service status

# 2. Recriar database se necessário
# Render: Delete + Create novo
# Railway: Reset via dashboard

# 3. Atualizar DATABASE_URL
```

### Problema: "Timeout"

**Solução:**
```bash
# 1. Aumentar timeout
# Em Render: Service > Settings > Build timeout
# Em Railway: N/A (automático)

# 2. Ver logs para ver o que trava
# 3. Otimizar código/migrations
```

### Problema: Deploy não inicia

**Solução:**
```bash
# 1. Verificar CI/CD
# GitHub > Actions > Ver workflow

# 2. Verificar secrets
# Settings > Secrets > Verificar DOCKER_USERNAME, etc

# 3. Logs do action
# Actions > Workflow run > See details
```

---

## 📊 Performance e Escalabilidade

### Métricas Recomendadas

```bash
# Monitorar
- http_requests_total (total de requisições)
- http_request_duration_seconds (latência)
- database_connections (conexões ativas)
- cache_hits (taxa de cache)
- errors (taxa de erro)
```

### Escalabilidade

**Render:**
- Mudar plan em Settings > Plan
- Aumenta automático

**Railway:**
- Aumentar memory/CPU em Settings
- Pronto!

**Local:**
- Usar Load Balancer (nginx)
- Scale horizontalmente

---

## 📚 Referências

- Render: https://render.com/docs
- Railway: https://docs.railway.app
- Docker: https://docs.docker.com
- FastAPI: https://fastapi.tiangolo.com
- PostgreSQL: https://www.postgresql.org/docs
- Redis: https://redis.io/docs

---

**🎉 Pronto! Deploy em produção em menos de 5 minutos!**

**Próximos passos:**
1. Escolher plataforma (Render recomendado)
2. Seguir passos acima
3. Verificar health checks
4. Monitorar logs
5. Configure alertas
6. Backup automático
7. 🚀 Vamo lá!
