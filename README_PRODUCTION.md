# Sistema Impressão 3D v4.0 - Enterprise Edition

![Version](https://img.shields.io/badge/version-4.0.0-blue.svg)
![Python](https://img.shields.io/badge/python-3.11%2B-blue.svg)
![Docker](https://img.shields.io/badge/docker-20.10%2B-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Status](https://img.shields.io/badge/status-Production%20Ready-brightgreen.svg)

**Sistema completo e profissional para gerenciamento, otimização e monitoramento de impressoras 3D com recursos avançados, IA integrada e escalabilidade empresarial.**

---

## 🚀 Destaques

### Core Features
- ✅ **REST API** completa com FastAPI (OpenAPI/Swagger)
- ✅ **GraphQL API** para queries avançadas
- ✅ **PostgreSQL** com SQLAlchemy ORM
- ✅ **Redis** para caching e performance
- ✅ **JWT Authentication** com 2FA
- ✅ **WebSocket** para comunicação real-time

### Advanced Features
- 🤖 **Machine Learning** - Predição de qualidade, otimização de parâmetros
- 🔗 **Blockchain** - Auditoria de impressões
- 📊 **Analytics** - Dashboard avançado com métricas
- 🔔 **Alerts** - Sistema configurável de alertas
- 📧 **Email** - Notificações automáticas
- 📱 **Mobile** - API pronta para iOS/Android
- 🌐 **PWA** - Progressive Web App support

### DevOps Features
- 🐳 **Docker** - Multi-stage builds, optimizado
- 🔄 **CI/CD** - GitHub Actions com 3 pipelines
- 🛡️ **Security** - Bandit, Trivy, CORS, rate limiting
- 📈 **Monitoring** - Prometheus, health checks
- 📝 **Logging** - Structured JSON logs, múltiplos níveis
- 📦 **Deployment** - Render, Railway, Kubernetes ready

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────┐
│          Frontend / Mobile / Integrations       │
├─────────────────────────────────────────────────┤
│           Nginx Reverse Proxy + SSL             │
├─────────────────────────────────────────────────┤
│    FastAPI + GraphQL + WebSocket + MCP          │
├─────────────────────────────────────────────────┤
│  Auth │ Cache │ ML │ Logging │ Monitoring      │
├─────────────────────────────────────────────────┤
│  PostgreSQL │ Redis │ Cloud Storage │ Email    │
└─────────────────────────────────────────────────┘
```

---

## 📋 Requisitos

### Mínimo
- Python 3.11+
- Docker & Docker Compose 20.10+
- 2GB RAM
- 5GB Storage

### Recomendado (Produção)
- Python 3.11+
- Docker & Docker Compose 20.10+
- 8GB+ RAM
- 20GB+ Storage
- PostgreSQL 15+
- Redis 7+

---

## ⚡ Quick Start

### 1. Local Development

```bash
# Clone repository
git clone https://github.com/your-org/impressao3d.git
cd "Projeto_de_Impressão 3D"

# Setup environment
cp .env.example .env.local

# Start services
docker-compose up -d

# Check services
docker-compose ps

# Access application
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
# GraphQL: http://localhost:8000/graphql
```

### 2. Run Tests

```bash
docker-compose exec api pytest tests/ -v --cov
```

### 3. Stop Services

```bash
docker-compose down
```

---

## 📦 Installation

### From Source

```bash
# Clone
git clone https://github.com/your-org/impressao3d.git

# Virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install
pip install -r requirements.txt

# Run
python main.py
```

### Docker

```bash
# Build
docker build -t impressao3d:4.0.0 .

# Run
docker run -d \
  -p 8000:8000 \
  -e DATABASE_URL=postgresql://... \
  -e REDIS_URL=redis://... \
  impressao3d:4.0.0
```

### Docker Compose (Recomendado)

```bash
docker-compose up -d
```

---

## 🔧 Configuration

### Environment Variables

```env
# Core
ENVIRONMENT=production
SECRET_KEY=<generate-secure-key>

# Database
DATABASE_URL=postgresql://user:pass@host/impressao3d
DATABASE_POOL_SIZE=20

# Cache
REDIS_URL=redis://host:6379/0

# Security
CORS_ORIGINS=["https://app.example.com"]
JWT_EXPIRATION_HOURS=24

# Email
SMTP_HOST=smtp.gmail.com
SMTP_USER=noreply@example.com
SMTP_PASSWORD=<app-password>

# Cloud
AWS_S3_BUCKET=backups
GOOGLE_CLOUD_PROJECT=project-id

# Features
FEATURE_ML_PREDICTIONS=true
FEATURE_WEBSOCKETS=true
```

Ver `.env.example` para lista completa de variáveis.

---

## 🚀 Deployment

### Local (Development)

```bash
docker-compose up -d
# API: http://localhost:8000
```

### Render.com (Recommended)

1. Push para GitHub
2. Create new Web Service no Render
3. Connect GitHub repository
4. Configure environment variables
5. Deploy automático

[Guia completo: DEPLOYMENT.md](./DEPLOYMENT.md)

### Railway.app

1. Create account no Railway
2. Connect GitHub
3. Add PostgreSQL + Redis
4. Configure variables
5. Deploy

### AWS / GCP / Azure

Ver seção de deployment para instruções específicas.

---

## 📚 API Documentation

### REST API (OpenAPI)

```bash
# Docs automática
http://localhost:8000/docs

# ReDoc
http://localhost:8000/redoc

# OpenAPI JSON
http://localhost:8000/openapi.json
```

### GraphQL

```bash
# GraphiQL Interface
http://localhost:8000/graphql

# Query example
query {
  printJobs(limit: 10) {
    id
    printer_name
    status
    progress
    created_at
  }
}
```

### Endpoints Principais

| Método | Endpoint | Descrição |
|--------|----------|-----------|
| POST | `/auth/login` | Login com credentials |
| POST | `/auth/register` | Registrar usuário |
| GET | `/api/v1/printers` | Listar impressoras |
| POST | `/api/v1/jobs` | Criar job de impressão |
| GET | `/api/v1/jobs/{id}` | Detalhe do job |
| GET | `/health/live` | Health check |

---

## 🧪 Testing

```bash
# Run all tests
pytest tests/ -v

# With coverage
pytest tests/ -v --cov=. --cov-report=html

# Specific test
pytest tests/test_api.py::test_health_check -v

# Integration tests
pytest tests/ -v -m integration
```

---

## 📊 Monitoring

### Health Checks

```bash
# Liveness
curl http://localhost:8000/health/live

# Readiness
curl http://localhost:8000/health/ready

# Full status
curl http://localhost:8000/health/status
```

### Metrics (Prometheus)

```bash
# Access metrics
curl http://localhost:8000/metrics
```

### Logs

```bash
# View logs
docker-compose logs -f api

# Filter errors
docker-compose logs api | grep ERROR

# JSON format
tail -f logs/api_json.log | jq .
```

---

## 🔐 Security

### Features
- ✅ HTTPS/TLS
- ✅ JWT Authentication
- ✅ Rate Limiting
- ✅ CORS Protection
- ✅ SQL Injection Prevention
- ✅ XSS Protection
- ✅ Automated Security Scanning
- ✅ Vulnerability Detection

### Best Practices
1. Sempre use HTTPS em produção
2. Rotate secrets regularmente
3. Enable 2FA
4. Monitor logs
5. Update dependencies

---

## 📖 Documentation

- [DEPLOYMENT.md](./DEPLOYMENT.md) - Guia de deployment
- [CONTRIBUTING.md](./CONTRIBUTING.md) - Como contribuir
- [CHANGELOG.md](./CHANGELOG.md) - Histórico de mudanças
- [Architecture Docs](./docs/ARCHITECTURE.md) - Arquitetura do sistema

---

## 🛠️ Troubleshooting

### Container não inicia

```bash
# Check logs
docker-compose logs api

# Restart container
docker-compose restart api

# Hard reset
docker-compose down -v
docker-compose up -d
```

### Database connection error

```bash
# Test connection
docker-compose exec -T db psql -U postgres -c "SELECT 1;"

# Check if service is running
docker-compose ps db

# Verify credentials
grep DATABASE_URL .env
```

### High memory usage

```bash
# Check processes
docker-compose stats

# Adjust pool sizes
# DATABASE_POOL_SIZE=10

# Restart
docker-compose restart
```

---

## 🤝 Contributing

We welcome contributions! Please see [CONTRIBUTING.md](./CONTRIBUTING.md) for details.

1. Fork repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'feat: add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

---

## 📄 License

This project is licensed under the MIT License - see [LICENSE](./LICENSE) file for details.

---

## 👨‍💻 Desenvolvido por

**Paulo Sérgio Santos Fontes**  
📞 (79) 9 8805-6632

---

## 🙏 Acknowledgments

- FastAPI team for excellent framework
- PostgreSQL & Redis communities
- Docker for containerization
- GitHub for CI/CD infrastructure

---

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/your-org/impressao3d/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-org/impressao3d/discussions)
- **Email**: dev@impressao3d.com
- **Documentation**: [Wiki](https://github.com/your-org/impressao3d/wiki)

---

## 🎯 Roadmap

### Próximas versões
- [ ] v4.1 - Advanced scheduling
- [ ] v4.2 - AR visualization
- [ ] v5.0 - Multi-site management
- [ ] v5.1 - AI-powered optimization

---

**Made with ❤️ for 3D printing enthusiasts**

![GitHub Stars](https://img.shields.io/github/stars/your-org/impressao3d?style=social)
![GitHub Forks](https://img.shields.io/github/forks/your-org/impressao3d?style=social)
