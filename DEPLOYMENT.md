# Deployment Guide - Sistema Impressão 3D v4.0

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Development](#local-development)
3. [Docker Deployment](#docker-deployment)
4. [Production Deployment](#production-deployment)
5. [Environment Configuration](#environment-configuration)
6. [Monitoring & Logs](#monitoring--logs)
7. [Troubleshooting](#troubleshooting)

---

## Prerequisites

- Docker & Docker Compose >= 20.10
- Python >= 3.11 (for local development)
- Git >= 2.30
- PostgreSQL CLI tools (optional, for direct DB access)
- 2GB+ RAM
- 5GB+ disk space

---

## Local Development

### Setup Environment

```bash
# Clone repository
git clone https://github.com/your-org/impressao3d.git
cd "Projeto_de_Impressão 3D"

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env.local

# Update .env.local with your local settings
# DATABASE_URL=postgresql://localhost/impressao3d_dev
# REDIS_URL=redis://localhost:6379/1
# ENVIRONMENT=development
```

### Run Locally

```bash
# Using docker-compose
docker-compose up -d

# Check services
docker-compose ps

# View logs
docker-compose logs -f api

# Run tests
pytest tests/ -v

# Access application
# API: http://localhost:8000
# Docs: http://localhost:8000/docs
# Health: http://localhost:8000/health/live
```

### Stop Services

```bash
docker-compose down
# Keep volumes: docker-compose down -v
```

---

## Docker Deployment

### Build Docker Image

```bash
# Build with version tag
VERSION=$(cat VERSION)
docker build -t impressao3d:$VERSION .
docker tag impressao3d:$VERSION impressao3d:latest

# Or use docker-compose
docker-compose build
```

### Push to Registry

```bash
# Login to registry
docker login ghcr.io -u <username> -p <token>

# Tag image
docker tag impressao3d:latest ghcr.io/your-org/impressao3d:latest

# Push image
docker push ghcr.io/your-org/impressao3d:latest
```

### Verify Image Health

```bash
# Run container
docker run -d --name test-container impressao3d:latest

# Wait 10 seconds for startup
sleep 10

# Check health
docker inspect test-container --format='{{.State.Health.Status}}'

# Clean up
docker stop test-container
docker rm test-container
```

---

## Production Deployment

### Option 1: Docker Compose (Simple)

```bash
# Create production environment file
cat > .env.prod << EOF
ENVIRONMENT=production
DATABASE_URL=postgresql://user:pass@db-host:5432/impressao3d
REDIS_URL=redis://cache-host:6379/0
LOG_LEVEL=INFO
SECRET_KEY=<generate-secure-key>
API_HOST=api.impressao3d.com
EOF

# Deploy stack
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d

# Verify services
docker-compose ps
```

### Option 2: Render.com (Recommended - Free Tier)

1. **Create Render Account**
   - Visit: https://render.com
   - Sign up with GitHub

2. **Connect Repository**
   - New > Web Service
   - Connect GitHub account
   - Select repository

3. **Configure Service**
   - Name: `impressao3d-api`
   - Region: US East
   - Runtime: Docker
   - Build Command: `docker build -t impressao3d .`
   - Start Command: `uvicorn api_p3_integration:app --host 0.0.0.0 --port $PORT`

4. **Environment Variables**
   - Add from `.env.example`
   - Set Production values

5. **Database (PostgreSQL on Render)**
   - Create PostgreSQL service
   - Link to web service
   - Set DATABASE_URL

6. **Deploy**
   - Render auto-deploys on git push
   - Check deployment logs

### Option 3: Railway.app

1. **Create Railway Account**
   - Visit: https://railway.app
   - Sign up with GitHub

2. **New Project**
   - Create new project
   - Select GitHub repository

3. **Add Services**
   - Add `api` service (Docker)
   - Add `PostgreSQL` plugin
   - Add `Redis` plugin

4. **Configure Environment**
   - Set variables from `.env.example`
   - Connect database automatically

5. **Deploy**
   - Auto-deploys on git push
   - Automatic SSL certificate

### Option 4: Kubernetes

```bash
# Create namespace
kubectl create namespace impressao3d

# Create secrets
kubectl create secret generic impressao3d-secrets \
  --from-literal=database-url=postgresql://... \
  --from-literal=redis-url=redis://... \
  -n impressao3d

# Apply manifests
kubectl apply -f k8s/deployment.yaml -n impressao3d
kubectl apply -f k8s/service.yaml -n impressao3d
kubectl apply -f k8s/ingress.yaml -n impressao3d

# Check deployment
kubectl get pods -n impressao3d
kubectl logs -f deployment/impressao3d-api -n impressao3d
```

---

## Environment Configuration

### Required Environment Variables

```env
# Core
ENVIRONMENT=production  # production, staging, development
SECRET_KEY=<generate-with-secrets.token_urlsafe(32)>
API_HOST=api.impressao3d.com

# Database
DATABASE_URL=postgresql://user:password@host:5432/impressao3d
DATABASE_POOL_SIZE=20
DATABASE_MAX_OVERFLOW=10

# Cache
REDIS_URL=redis://host:6379/0
REDIS_CACHE_DEFAULT_TIMEOUT=300

# Security
CORS_ORIGINS=["https://app.impressao3d.com", "https://www.impressao3d.com"]
ALLOWED_HOSTS=["api.impressao3d.com", "www.impressao3d.com"]

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=noreply@impressao3d.com
SMTP_PASSWORD=<app-specific-password>

# Logging
LOG_LEVEL=INFO
LOG_FORMAT=json  # json or standard

# AWS/Cloud
AWS_ACCESS_KEY_ID=<if-using-s3>
AWS_SECRET_ACCESS_KEY=<if-using-s3>
AWS_S3_BUCKET=impressao3d-backups

# Google Cloud
GOOGLE_CLOUD_PROJECT=<project-id>
GOOGLE_CLOUD_STORAGE_BUCKET=impressao3d-cloud

# API Keys
OPENAI_API_KEY=<if-using-ai>
GITHUB_TOKEN=<for-webhooks>
```

### Generate Secure Secret Key

```python
import secrets
import base64

key = base64.urlsafe_b64encode(secrets.token_bytes(32)).decode()
print(f"SECRET_KEY={key}")
```

---

## Monitoring & Logs

### View Logs

```bash
# Docker Compose
docker-compose logs -f api
docker-compose logs -f db
docker-compose logs -f cache

# Kubernetes
kubectl logs -f deployment/impressao3d-api -n impressao3d

# File logs
tail -f logs/api_errors.log
tail -f logs/api_debug.log
```

### Health Checks

```bash
# Liveness probe
curl http://localhost:8000/health/live

# Readiness probe
curl http://localhost:8000/health/ready

# Full system status
curl http://localhost:8000/health/status
```

### Metrics (Prometheus)

```bash
# Access metrics
curl http://localhost:8000/metrics

# Prometheus scrape target
# scrape_configs:
#   - job_name: 'impressao3d-api'
#     static_configs:
#       - targets: ['localhost:8000']
```

### Database Maintenance

```bash
# Backup PostgreSQL
docker-compose exec db pg_dump -U postgres impressao3d > backup.sql

# Restore from backup
docker-compose exec -T db psql -U postgres impressao3d < backup.sql

# Check database size
docker-compose exec db psql -U postgres -c "SELECT pg_size_pretty(pg_database_size('impressao3d'));"

# Vacuum (optimize)
docker-compose exec db psql -U postgres -c "VACUUM ANALYZE;"
```

---

## Troubleshooting

### Common Issues

**Container won't start**
```bash
# Check logs
docker-compose logs api

# Verify resources
docker stats

# Check configuration
env | grep -E "DATABASE|REDIS"
```

**Database connection failed**
```bash
# Test connection
docker-compose exec -T db psql -U postgres -c "SELECT 1;"

# Check if service is running
docker-compose ps db

# Verify credentials
grep DATABASE_URL .env
```

**High memory usage**
```bash
# Check processes
docker-compose stats

# Adjust pool sizes in environment
# DATABASE_POOL_SIZE=10
# REDIS_CACHE_DEFAULT_TIMEOUT=300

# Restart containers
docker-compose restart
```

**API endpoint timeout**
```bash
# Check if service is responding
curl -v http://localhost:8000/health/live

# View detailed logs
docker-compose logs -f api --tail=100

# Increase timeout in nginx
# proxy_read_timeout 60s;
```

**Stuck processes**
```bash
# Force restart
docker-compose restart api

# Hard reset all containers
docker-compose down -v
docker-compose up -d
```

---

## Production Checklist

- [ ] Environment variables configured
- [ ] Database backups configured
- [ ] Logs forwarded to aggregation service
- [ ] Monitoring alerts set up
- [ ] SSL/TLS certificates installed
- [ ] Rate limiting enabled
- [ ] CORS properly configured
- [ ] Security headers configured
- [ ] Database indexes created
- [ ] Cache warming script running
- [ ] Automated health checks active
- [ ] Failover procedure documented
- [ ] Rollback procedure tested
- [ ] Team notified of deployment

---

## Support & Contact

For deployment support:
- Documentation: https://github.com/your-org/impressao3d/wiki
- Issues: https://github.com/your-org/impressao3d/issues
- Email: devops@impressao3d.com
