# 🚀 GUIA DE EXECUÇÃO - SISTEMA v4.0 ULTRA

## ⚡ QUICK START (5 minutos)

```bash
# 1. Setup
cd "g:\Python\Projeto_de_Impressão 3D"
pip install -r requirements.txt

# 2. Run API
uvicorn api_p3_integration:app --reload --host 0.0.0.0 --port 8000

# 3. Access
- API: http://localhost:8000
- Docs: http://localhost:8000/api/docs
- GraphQL: http://localhost:8000/graphql
```

---

## 📋 OPÇÕES DE EXECUÇÃO

### OPÇÃO 1: API Pura (FastAPI)
```bash
uvicorn api_p3_integration:app --reload
# → http://localhost:8000
```

### OPÇÃO 2: Dashboard (Streamlit)
```bash
pip install streamlit
streamlit run streamlit_app.py
# → http://localhost:8501
```

### OPÇÃO 3: GUI Desktop (CustomTkinter)
```bash
python main.py
# → Janela desktop
```

### OPÇÃO 4: Docker Compose (Produção)
```bash
docker-compose up -d
# → API em :8000
# → PostgreSQL em :5432
# → Redis em :6379
# → Nginx em :80/:443
```

### OPÇÃO 5: Tudo Junto
```bash
# Terminal 1: API
uvicorn api_p3_integration:app --reload

# Terminal 2: Dashboard
streamlit run streamlit_app.py

# Terminal 3: GUI
python main.py

# Terminal 4: Monitorar
tail -f logs/app_debug.log
```

---

## 🧪 TESTES

```bash
# Instalar pytest
pip install pytest pytest-cov

# Rodas todos os testes
pytest tests/ -v --cov

# Teste específico
pytest tests/test_complete.py::TestBancoDados -v

# Com cobertura HTML
pytest tests/ --cov --cov-report=html
# Abra: htmlcov/index.html
```

---

## 📚 ENDPOINTS PRINCIPAIS

### Health (P1)
```
GET  /health/live                  Liveness
GET  /health/ready                 Readiness
GET  /health                       Detalhado
```

### API Versionamento (P2)
```
GET  /api/versions                 Lista versões
```

### Search (P2)
```
GET  /api/v2/modelos/search?q=...  Busca
GET  /api/v2/modelos/autocomplete  Autocomplete
GET  /api/v2/modelos/facets        Facetas
```

### Notificações (P2)
```
POST /api/v2/impressoes/{id}/notify  Notifica
```

### GraphQL (P3)
```
POST /graphql                      Query/Mutation
GET  /graphql/schema               Introspection
GET  /graphql/docs                 Documentação
```

### PWA (P3)
```
GET  /manifest.json                Manifest
GET  /service-worker.js            Service Worker
GET  /offline                      Página offline
POST /api/pwa/notify               Push notification
```

### ML (P3)
```
POST /api/ml/predict-time          Prediz tempo
POST /api/ml/recommend             Recomenda parâmetros
```

### Blockchain (P3)
```
POST /api/blockchain/register-impressao  Registra
GET  /api/blockchain/auditoria          Auditoria
```

### WebRTC (P3)
```
POST /api/webrtc/stream/start      Inicia stream
POST /api/webrtc/peer/connect      Conecta peer
GET  /api/webrtc/stats             Estatísticas
```

---

## 🐳 DOCKER (Produção)

### Build
```bash
docker build -t impressao3d:latest .
```

### Run (Standalone)
```bash
docker run -p 8000:8000 impressao3d:latest
```

### Compose (Completo)
```bash
# Start
docker-compose up -d

# Logs
docker-compose logs -f api

# Stop
docker-compose down
```

### Status
```bash
docker-compose ps
docker-compose logs
docker stats
```

---

## ⚙️ CONFIGURAÇÃO

### Arquivo .env
```env
ENVIRONMENT=production
DATABASE_URL=postgresql://user:pass@db:5432/impressao3d
REDIS_URL=redis://cache:6379/0
SECRET_KEY=sua-chave-secura-aqui
LOG_LEVEL=INFO
```

### Validar Config
```bash
python -c "from config import config; config.validate()"
```

---

## 📊 MONITORAMENTO

### Logs em Tempo Real
```bash
tail -f logs/app_debug.log
tail -f logs/app_json.log
tail -f logs/app_errors.log
```

### Health Check
```bash
curl http://localhost:8000/health/ready
```

### Métricas
```bash
# CPU, Memory, Disk
docker stats
```

---

## 🔄 ATUALIZAR CÓDIGO

```bash
# Pull changes
git pull

# Instalar novas dependências
pip install -r requirements.txt

# Migrate banco
python -c "from migrations_config import MigrationsManager; MigrationsManager().upgrade()"

# Restart
docker-compose restart api
```

---

## 🚨 TROUBLESHOOTING

### Porta ocupada
```bash
# Windows
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Database erro
```bash
# Reconnect
python -c "from migrations_config import MigrationsManager; m = MigrationsManager(); m.upgrade()"
```

### Cache erro
```bash
# Redis flush
redis-cli FLUSHALL
```

### Logs cheios
```bash
# Limpar
rm logs/*.log
docker-compose restart api
```

---

## 📞 RESUMO RÁPIDO

| Comando | Função |
|---------|--------|
| `uvicorn api_p3_integration:app --reload` | API dev |
| `streamlit run streamlit_app.py` | Dashboard |
| `python main.py` | GUI Desktop |
| `docker-compose up -d` | Production |
| `pytest tests/ -v --cov` | Testes |
| `curl http://localhost:8000/health/ready` | Health |

---

**Sistema Pronto! Escolha uma opção acima e comece!** 🚀
