# 🚀 Guia Visual - Deploy em Render.com

**Tempo total: ~15 minutos**

---

## 📋 Pré-requisitos

✅ GitHub account com seu repositório  
✅ Render.com account (cria gratuitamente)  
✅ Variáveis de produção (.env.production)  

---

## 🎯 Passo 1: Preparar Variáveis de Ambiente

### Execute o setup automático:

```bash
# Windows
python setup_production.py --render

# Linux/Mac
python3 setup_production.py --render
```

**O que será criado:**
- `.env.production` - Variáveis com secrets aleatórios
- `render.yaml` - Configuração de deploy
- `docker-compose.prod.yml` - Para teste local

**Arquivo .env.production será gerado com:**
```
SECRET_KEY=xxxxx-aleatório-xxxxx
JWT_SECRET=xxxxx-aleatório-xxxxx
API_KEY=xxxxx-aleatório-xxxxx
DATABASE_URL=postgresql://...
REDIS_URL=redis://...
```

---

## 🌐 Passo 2: Acessar Render.com

1. Abra https://render.com
2. Clique em **"Sign up"** (ou **"Sign in"** se já tem conta)
3. Escolha **"Sign up with GitHub"**

```
┌─────────────────────────────────────┐
│  Sign up with GitHub                │
│  Sign up with Google                │
│  Sign up with Email                 │
└─────────────────────────────────────┘
     ↓ Clique em GitHub
```

---

## 🔐 Passo 3: Autorizar Render no GitHub

Render pedirá permissão:

```
✅ Check repository access
✅ Allow Render to push to your repos  
✅ Authorize render-oss
```

Clique em **"Authorize render-oss"**

---

## ⚙️ Passo 4: Criar Web Service

### Na dashboard do Render:

1. Clique em **"New +"** (canto superior direito)

```
┌──────────────────────────────────┐
│  New +                      👇    │
│  ├─ Web Service                  │
│  ├─ Background Worker            │
│  ├─ PostgreSQL                   │
│  ├─ Redis                        │
│  └─ Cron Job                     │
└──────────────────────────────────┘
```

2. Clique em **"Web Service"**

---

## 📦 Passo 5: Selecionar Repositório

```
┌──────────────────────────────────┐
│  Connect your repository         │
│                                  │
│  GitHub: [Authorize]             │
│  GitLab: [Authorize]             │
│  Render Repo: [Authorize]        │
└──────────────────────────────────┘
     ↓ Selecione seu repositório
```

**Procure por:** `Projeto_de_Impress-o-3D`

**Ou procure por:** `Projeto de Impressão 3D`

Clique em **"Connect"**

---

## 🛠️ Passo 6: Configurar Web Service

```
┌──────────────────────────────────────────┐
│  Web Service Settings                    │
├──────────────────────────────────────────┤
│                                          │
│  Name *                                  │
│  impressao3d-api                         │
│                                          │
│  Region *                                │
│  São Paulo (Brazil) [v]                  │
│                                          │
│  Branch *                                │
│  master                                  │
│                                          │
│  Root Directory                          │
│  [deixe em branco]                       │
│                                          │
│  Runtime                                 │
│  Python 3                                │
│                                          │
│  Build Command                           │
│  pip install -r requirements.txt         │
│                                          │
│  Start Command                           │
│  uvicorn api_p3_integration:app \        │
│    --host 0.0.0.0 --port $PORT           │
│                                          │
└──────────────────────────────────────────┘
```

**Clique em "Advanced" para mais opções →**

---

## 🔧 Passo 7: Configurações Avançadas

```
┌──────────────────────────────────────────┐
│  Advanced Settings                       │
├──────────────────────────────────────────┤
│                                          │
│  Health Check Path                       │
│  /health/live                            │
│                                          │
│  Health Check Protocol                   │
│  HTTP                                    │
│                                          │
│  Auto-Deploy                             │
│  ✅ Yes (acionado a cada git push)      │
│                                          │
│  Autoscaling                             │
│  ⭕ Off (plano free não suporta)        │
│                                          │
│  Disk Size                               │
│  5 GB                                    │
│                                          │
└──────────────────────────────────────────┘
```

---

## 🔐 Passo 8: Adicionar Variáveis de Ambiente

**Clique em "Advanced" → "Environment Variables"**

```
┌──────────────────────────────────────────┐
│  Environment Variables                   │
├──────────────────────────────────────────┤
│                                          │
│  ENVIRONMENT = production                │
│  LOG_LEVEL = INFO                        │
│  CORS_ORIGINS = ["https://seu-dom.com"]  │
│  WORKERS = 4                             │
│                                          │
│  [+] Add more                            │
│                                          │
└──────────────────────────────────────────┘
```

**Copie também de seu .env.production:**
- `SECRET_KEY`
- `JWT_SECRET`
- `API_KEY`

---

## 📊 Passo 9: Criar PostgreSQL Database

**Volte à dashboard do Render**

1. Clique em **"New +"** → **"PostgreSQL"**

```
┌──────────────────────────────────────────┐
│  PostgreSQL Settings                     │
├──────────────────────────────────────────┤
│                                          │
│  Name *                                  │
│  impressao3d-db                          │
│                                          │
│  Database *                              │
│  impressao3d                             │
│                                          │
│  User *                                  │
│  appuser                                 │
│                                          │
│  Region *                                │
│  São Paulo (Brazil)                      │
│                                          │
│  PostgreSQL Version                      │
│  15                                      │
│                                          │
└──────────────────────────────────────────┘
```

2. Clique em **"Create Database"**

3. **Copie a DATABASE_URL** (você vai precisar dela)

```
postgresql://appuser:xxxxxxxxxxxxxx@localhost:5432/impressao3d
```

---

## 💾 Passo 10: Criar Redis Cache

**Volte à dashboard do Render**

1. Clique em **"New +"** → **"Redis"**

```
┌──────────────────────────────────────────┐
│  Redis Settings                          │
├──────────────────────────────────────────┤
│                                          │
│  Name *                                  │
│  impressao3d-cache                       │
│                                          │
│  Region *                                │
│  São Paulo (Brazil)                      │
│                                          │
│  Max Memory Policy                       │
│  allkeys-lru (remove any key)            │
│                                          │
│  Eviction Policy                         │
│  LRU (Least Recently Used)               │
│                                          │
└──────────────────────────────────────────┘
```

2. Clique em **"Create Redis"**

3. **Copie a REDIS_URL** (você vai precisar dela)

```
redis://:xxxxxxxxxxxxxx@localhost:6379
```

---

## 🔗 Passo 11: Conectar Database e Cache

**Volte ao Web Service**

1. Vá para **"Settings"** → **"Environment"**

2. Adicione as variáveis:

```
DATABASE_URL = [copie-do-PostgreSQL]
REDIS_URL = [copie-do-Redis]
```

3. Clique em **"Save Changes"**

---

## 🚀 Passo 12: Deploy!

**Volte ao Web Service**

```
┌──────────────────────────────────────────┐
│  Deployment Status                       │
├──────────────────────────────────────────┤
│                                          │
│  Status: Building...  ⏳                 │
│  Progress: 45%                           │
│                                          │
│  Build Logs:                             │
│  ✓ Cloning repository                   │
│  ✓ Installing dependencies               │
│  ⏳ Building application...              │
│                                          │
└──────────────────────────────────────────┘
```

**Aguarde 2-3 minutos...**

Quando mudar para **"Live"** (verde ✅), seu sistema está em produção!

---

## ✅ Passo 13: Verificar Deploy

**URLs finais:**

```
API:        https://impressao3d-api.onrender.com
Docs:       https://impressao3d-api.onrender.com/api/docs
Health:     https://impressao3d-api.onrender.com/health/live
Metrics:    https://impressao3d-api.onrender.com/metrics
```

**Teste no terminal:**

```bash
# Windows PowerShell
Invoke-WebRequest -Uri "https://impressao3d-api.onrender.com/health/live"

# Linux/Mac
curl https://impressao3d-api.onrender.com/health/live
```

**Esperado:**
```json
{
  "status": "live",
  "timestamp": "2026-11-30T12:00:00Z"
}
```

---

## 🔍 Passo 14: Health Checks Avançados

**Para verificação completa:**

```bash
python health_check_advanced.py --url https://impressao3d-api.onrender.com
```

**Resultado esperado:**
```
✅ LIVENESS - API viva
✅ READINESS - API pronta
✅ HEALTH - Componentes OK
✅ API INFO - Sistema respondendo
✅ DOCUMENTAÇÃO - Swagger acessível
✅ MÉTRICAS - Prometheus ativo
```

---

## 🎉 Parabéns!

Seu sistema está **100% em produção**! 🚀

```
✅ API rodando em https://impressao3d-api.onrender.com
✅ Database: PostgreSQL 15 (automático)
✅ Cache: Redis 7 (automático)
✅ HTTPS: Automático (Let's Encrypt)
✅ Uptime: 99.9%
✅ Auto-deploy: Ligado (git push → deploy)
```

---

## 🚨 Troubleshooting

### "502 Bad Gateway"

**Causas comuns:**
- DATABASE_URL inválida
- REDIS_URL inválida
- Build falhou

**Solução:**
1. Vá para "Logs" na dashboard
2. Procure por erros
3. Verifique DATABASE_URL e REDIS_URL

### "Build failed"

**Causas comuns:**
- requirements.txt inválido
- Versão Python incompatível
- Dependencies faltando

**Solução:**
1. Verifique requirements.txt localmente
2. Test: `pip install -r requirements.txt`
3. Faça push das correções

### "Application took too long to start"

**Causas comuns:**
- Database não inicializou
- Migrations rodando
- Timeout curto

**Solução:**
1. Aumentar Health Check Timeout: 30s
2. Aguardar database inicializar
3. Ver logs

---

## 📚 Referências

- Render Docs: https://docs.render.com
- FastAPI: https://fastapi.tiangolo.com
- PostgreSQL: https://www.postgresql.org
- Redis: https://redis.io

---

## 💬 Próximos Passos

- [ ] Testar todos os endpoints
- [ ] Configurar custom domain
- [ ] Setup alertas
- [ ] Configurar backups
- [ ] Load testing
- [ ] Performance tuning

---

**Sistema Impressão 3D v4.0 está em produção! 🚀**
