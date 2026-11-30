# Quick Start - 5 Passos para Começar

**Tempo estimado:** 10 minutos  
**Pré-requisitos:** Git, Docker Desktop, Python 3.11+

---

## 1️⃣ Clonar e Preparar

```bash
# Clonar repositório
git clone https://github.com/paulossf67/Projeto_de_Impress-o-3D.git
cd Projeto_de_Impress-o-3D

# Criar .env (cópia do exemplo)
cp .env.example .env

# Para desenvolvimento, editar .env:
ENVIRONMENT=development
DEBUG=true
LOG_LEVEL=DEBUG
SECRET_KEY=dev-key-change-in-production
```

---

## 2️⃣ Setup Local (Desenvolvimento)

### Opção A: Com Docker (recomendado)
```bash
# Build da imagem
docker build -t impressao3d:4.0.0 .

# Iniciar containers
docker-compose up -d

# Verificar status
docker-compose ps
```

### Opção B: Sem Docker
```bash
# Criar venv
python -m venv venv

# Ativar venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt

# Iniciar API
uvicorn api_p3_integration:app --reload --port 8000

# Em outro terminal, iniciar Dashboard
streamlit run dashboard_streamlit.py
```

---

## 3️⃣ Verificar Health Checks

```bash
# API viva?
curl http://localhost:8000/health/live

# API pronta?
curl http://localhost:8000/health/ready

# Root endpoint
curl http://localhost:8000/

# Dashboard (se rodando localmente)
# Abrir: http://localhost:8501
```

Esperado: HTTP 200 OK em todos

---

## 4️⃣ Testar Aplicação

### Teste da API
```bash
# Listar impressoras (exemplo)
curl http://localhost:8000/api/v1/impressoras

# Healthcheck completo
curl http://localhost:8000/health/ready -v
```

### Teste do Dashboard
```bash
# Abrir no navegador
http://localhost:8501

# Verificar componentes:
- Visualização 3D
- Status de impressoras
- Gráficos
- Integração real-time
```

### Teste Banco de Dados
```bash
# Se usando Docker:
docker-compose exec db psql -U postgres -d impressao3d -c "SELECT version();"

# Resultado esperado: PostgreSQL 15...
```

---

## 5️⃣ Deploy para Produção

### Escolher Plataforma

**Render.com** (⭐ Recomendado - 2 min)
```bash
# Apenas fazer push! Render detecta e deploya automaticamente
git add .
git commit -m "Production ready"
git push origin master
```

**Railway.app** (3 min)
```bash
# 1. Ir para https://railway.app
# 2. Create New > Deploy from GitHub
# 3. Select Projeto_de_Impress-o-3D
# 4. Add environment variables
# 5. Railway infra automática
```

---

## 🔗 URLs Locais (Dev)

| Serviço | URL | Porta |
|---------|-----|-------|
| API | http://localhost:8000 | 8000 |
| Dashboard | http://localhost:8501 | 8501 |
| PostgreSQL | localhost:5432 | 5432 |
| Redis | localhost:6379 | 6379 |
| Nginx | http://localhost | 80 |

---

## 📋 Variáveis Essenciais (.env)

```bash
# Mínimo para funcionar
ENVIRONMENT=development
SECRET_KEY=change-me-in-production-with-32-chars-min
DATABASE_URL=postgresql://postgres:postgres@localhost/impressao3d
REDIS_URL=redis://localhost:6379/0

# Para features
EMAIL_ENABLED=false  # true se tiver email configurado
FEATURE_ML_PREDICTIONS=false  # true se tiver TensorFlow treinado
FEATURE_CLOUD_SYNC=false  # true se tiver AWS/Google configurado
```

---

## 🆘 Troubleshooting Rápido

| Problema | Solução |
|----------|---------|
| "Port 8000 already in use" | `lsof -i :8000` e matar processo |
| "Cannot connect to Docker daemon" | Iniciar Docker Desktop |
| "psql: command not found" | Instalar PostgreSQL CLI |
| "Module not found" | `pip install -r requirements.txt` |
| "CORS error" | Verificar CORS_ORIGINS em .env |

---

## 📚 Próximos Passos

1. ✅ Local funcionando
2. 🚀 Deploy em Render.com (5 min)
3. 📊 Setup Monitoring (Prometheus + Grafana)
4. 🔐 Setup SSL (automático em Render)
5. 📧 Configurar notifications
6. 📱 Testar mobile API
7. 🤖 Treinar ML models

---

## 💡 Dicas

- Use `docker-compose logs -f api` para ver logs em tempo real
- Variáveis de ambiente override .env automaticamente
- Reset database: `docker-compose down -v && docker-compose up -d`
- Backup automático: `docker exec impressao3d-db pg_dump -U postgres impressao3d > backup.sql`

---

**Pronto! 🎉 Sistema rodando em produção em 10 minutos!**
