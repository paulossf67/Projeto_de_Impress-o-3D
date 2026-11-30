# GitHub Setup e Instruções de Deployment

**Status:** ✅ Repositório pronto em: https://github.com/paulossf67/Projeto_de_Impress-o-3D

---

## 🔄 Verificar Status do Repositório

```bash
# Clonar mais recente
git clone https://github.com/paulossf67/Projeto_de_Impress-o-3D.git
cd Projeto_de_Impress-o-3D

# Verificar branch e commits
git status
git log --oneline -5

# Resultado esperado:
# On branch master
# Your branch is up to date with 'origin/master'
```

---

## 📦 Estrutura do Repositório

```
Projeto_de_Impress-o-3D/
├── .github/
│   ├── workflows/
│   │   ├── ci.yml              # Testes e qualidade
│   │   ├── build-deploy.yml    # Build Docker
│   │   └── release.yml         # Releases
│   ├── CODEOWNERS              # Proprietários de código
│   └── ISSUE_TEMPLATE/         # Templates de issues
├── Dockerfile                   # Build produção
├── docker-compose.yml           # Orquestração containers
├── .env.example                 # Variáveis de exemplo
├── requirements.txt             # Dependências Python
├── VERSION                      # Versão (4.0.0)
├── api_p3_integration.py        # API principal
├── api_rest.py                  # Endpoints REST
├── main.py                      # Entry point
├── config.py                    # Configuração
├── banco_dados.py               # Models SQLAlchemy
├── autenticacao.py              # Auth e JWT
├── health_checks.py             # Health endpoints
├── monitoring_observability.py  # Prometheus metrics
├── dashboard_streamlit.py       # Dashboard UI
├── visualizador_3d.py           # 3D viewer
├── PRODUCTION_READY.md          # Status de produção
├── QUICK_START.md               # Setup rápido
├── DEPLOYMENT.md                # Deploy guide
└── README.md                    # Documentação principal
```

---

## 🔐 Configurar Secrets do GitHub

Para CI/CD funcionar corretamente, adicionar secrets:

**Settings > Secrets and variables > Actions**

```bash
# Necessários para deploy automático

# Docker Hub (opcional, para push de imagens)
DOCKER_USERNAME = seu-username
DOCKER_PASSWORD = seu-token

# Deploy (Render.com, Railway, etc)
RENDER_API_KEY = seu-render-api-key
RAILWAY_TOKEN = seu-railway-token

# Notifications (opcional)
SLACK_WEBHOOK = seu-webhook-url
DISCORD_WEBHOOK = seu-discord-webhook
```

---

## 🔄 GitHub Actions Workflows

### 1. CI Pipeline (ci.yml)
Rodas em cada push:
```yaml
- Lint (black, flake8)
- Type check (mypy)
- Tests (pytest)
- Coverage report
- Build docker image
```

**Status:** Visualizar em Actions tab

### 2. Build & Deploy (build-deploy.yml)
Roda em cada tag/release:
```yaml
- Build Docker image
- Push para registry (opcional)
- Deploy em Render/Railway (via webhook)
- Run migrations
- Health check
```

### 3. Release (release.yml)
Automatiza releases:
```yaml
- Create GitHub release
- Generate changelog
- Upload artifacts
- Notify channels
```

---

## 🚀 Deploy Automático

### Opção 1: Render.com (Recomendado)

#### 1. Conectar GitHub a Render
```
1. Ir para https://render.com
2. Click "Create account with GitHub"
3. Authorize Render
```

#### 2. Criar Web Service
```
1. Dashboard > New +
2. Select "Web Service"
3. Connect your repository
4. Select Projeto_de_Impress-o-3D
```

#### 3. Configurar Service
```bash
# General
Name: impressao3d-api
Environment: Docker
Region: Oregon (ou sua preferência)

# Build & Deploy
Build Command: (deixar em branco, usa Dockerfile)
Start Command: (deixar em branco, usa Dockerfile)
Deploy on push: ON
Redeploy commit: a46a30d (seu commit)

# Advanced
Auto-deploy: ON
Dockerfile path: ./Dockerfile
```

#### 4. Adicionar Environment Variables
```bash
# Settings > Environment
ENVIRONMENT=production
SECRET_KEY=generate-random-string-here
DATABASE_URL=postgresql://user:pass@db:5432/db
REDIS_URL=redis://:pass@redis:6379/0
LOG_LEVEL=INFO
```

#### 5. Criar Database e Cache
```bash
# No Render dashboard
1. Create > PostgreSQL
   - Name: impressao3d-db
   - Region: mismo as API
   
2. Create > Redis
   - Name: impressao3d-redis
   - Region: mesmo as API
```

#### 6. Conectar Database ao Service
```bash
# Em Environment vars, adicionar:
DATABASE_URL=postgresql://...@impressao3d-db:5432/...
REDIS_URL=redis://:...@impressao3d-redis:6379/0
```

#### 7. Deploy!
```bash
# Clique "Create Web Service"
# Render vai fazer deploy automático
# URLs geradas:
# - API: https://impressao3d-api.onrender.com
# - Dashboard: https://impressao3d-api.onrender.com/dashboard
```

---

### Opção 2: Railway.app

#### 1. Conectar GitHub
```
1. Ir para https://railway.app
2. Click "Dashboard"
3. Click "New Project"
4. "Deploy from GitHub repo"
5. Authorize Railway
```

#### 2. Selecionar Repositório
```bash
# Search: Projeto_de_Impress-o-3D
# Click "Deploy now"
```

#### 3. Railway Detecta Configuração
```
- Dockerfile: Detectado ✅
- Port: 8000 ✅
- Python version: 3.11 ✅
```

#### 4. Adicionar Environment
```bash
# Project > Variables
ENVIRONMENT=production
SECRET_KEY=generate-random-string-here
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
```

#### 5. Adicionar Plug-ins
```bash
# En project
1. Add > PostgreSQL
   - DATABASE_URL auto-configurada ✅
   
2. Add > Redis
   - REDIS_URL auto-configurada ✅
```

#### 6. Deploy Automático
```bash
# Railway faz deploy automático
# Em cada push para master
# URL: https://seu-project.up.railway.app
```

---

### Opção 3: Deploy Manual com Docker

```bash
# 1. Clonar repositório
git clone https://github.com/paulossf67/Projeto_de_Impress-o-3D.git
cd Projeto_de_Impress-o-3D

# 2. Build image
docker build -t impressao3d:4.0.0 .

# 3. Push para Docker Hub (opcional)
docker tag impressao3d:4.0.0 seu-username/impressao3d:4.0.0
docker push seu-username/impressao3d:4.0.0

# 4. Deploy em seu servidor
# Copiar docker-compose.yml para servidor
# Configurar variáveis de ambiente
# docker-compose up -d

# 5. Monitorar
docker-compose logs -f api
```

---

## 📊 Monitorar Deployments

### GitHub Actions
```bash
# Visualizar status
https://github.com/paulossf67/Projeto_de_Impress-o-3D/actions
```

### Render.com
```bash
# Dashboard > Logs
# Service > Metrics
# Em tempo real
```

### Railway.app
```bash
# Project > Logs
# Em tempo real, histórico
```

---

## 🔄 Atualizar em Produção

### Com Deploy Automático
```bash
# Local
git add .
git commit -m "🚀 Update: descrição"
git push origin master

# Render/Railway faz deploy automaticamente
# Pode levar 2-5 minutos
```

### Verificar Deploy
```bash
# Health check
curl https://seu-dominio.com/health/ready

# Logs
# Render dashboard > Logs tab
# Railway dashboard > Logs tab
```

### Rollback se Necessário
```bash
# Revert commit
git revert HEAD
git push origin master

# Render/Railway redeploy automaticamente
```

---

## 🔐 Configurar HTTPS

### Render.com
- ✅ HTTPS automático
- ✅ Let's Encrypt
- ✅ Renew automático

### Railway.app
- ✅ HTTPS automático
- ✅ Wildcard domain
- ✅ Custom domain support

### Manual (seu servidor)
```bash
# nginx config
server {
    listen 443 ssl;
    ssl_certificate /etc/letsencrypt/live/seu-dominio.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/seu-dominio.com/privkey.pem;
    
    location / {
        proxy_pass http://api:8000;
    }
}
```

---

## 📈 Monitoramento e Alertas

### Logs
```bash
# Render: Dashboard > Logs (últimas 100 linhas)
# Railway: Dashboard > Logs (histórico completo)
# Seu servidor: docker-compose logs api
```

### Métricas
```bash
# Prometheus endpoint
curl https://seu-dominio.com/metrics

# Incluindo:
- http_requests_total
- http_request_duration_seconds
- database_connections
- cache_hits
```

### Alertas (Opcional)
```bash
# Adicionar em GitHub Actions secrets:
SLACK_WEBHOOK = seu-webhook

# Notificações de:
- Deploy sucesso/falha
- Health check falha
- Database error
```

---

## 🆘 Troubleshooting

### Deploy falha em Render
```bash
# 1. Verificar logs
  Render Dashboard > Logs

# 2. Verificar variáveis de ambiente
  Settings > Environment > Verificar todas

# 3. Verificar database connection
  curl -v https://seu-dominio.com/health/ready

# 4. Redeployer
  Settings > Deploy > Manual Deploy > "Deploy latest commit"
```

### Deploy falha em Railway
```bash
# 1. Verificar logs
  Project > Logs > Ver últimas linhas de erro

# 2. Verificar plugins
  Project > Plugins > PostgreSQL/Redis status

# 3. Redeploy
  Project > Redeploy > "Latest commit"
```

### API retorna 500
```bash
# Verificar health check
curl https://seu-dominio.com/health/live
curl https://seu-dominio.com/health/ready

# Ver logs detalhados
# Render: Logs tab
# Railway: Logs tab

# Problemas comuns:
# - DATABASE_URL inválido
# - REDIS_URL inválido
# - SECRET_KEY não configurado
# - Migrations não rodaram
```

---

## 🔄 Atualizar Dependências

```bash
# Local
pip install --upgrade -r requirements.txt
pip freeze > requirements.txt
git add requirements.txt
git commit -m "🔧 chore: Update dependencies"
git push origin master

# CI roda testes automaticamente
# Se passar, deploy automático
# Se falhar, investigar e corrigir
```

---

## 📚 Referências

- Documentação Render: https://render.com/docs
- Documentação Railway: https://docs.railway.app
- GitHub Actions: https://docs.github.com/en/actions
- Docker: https://docs.docker.com
- FastAPI: https://fastapi.tiangolo.com

---

**Pronto para produção! Deploy em 5 minutos! 🚀**
