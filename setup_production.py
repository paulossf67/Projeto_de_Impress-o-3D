#!/usr/bin/env python3
"""
Sistema Impressão 3D v4.0 - Setup Automático para Produção
Automatiza toda a configuração e deploy em Render.com

Uso:
    python setup_production.py          # Setup completo
    python setup_production.py --local  # Setup local com Docker
    python setup_production.py --render # Setup para Render
"""

import os
import sys
import json
import secrets
import subprocess
from pathlib import Path
from typing import Dict
import argparse


class ProductionSetup:
    """Gerenciador de setup para produção."""

    def __init__(self):
        self.project_root = Path(__file__).parent
        self.env_file = self.project_root / ".env.production"
        self.render_config = self.project_root / "render.yaml"

    def generate_secrets(self) -> Dict[str, str]:
        """Gera segredos aleatórios seguros."""
        return {
            "SECRET_KEY": secrets.token_urlsafe(32),
            "JWT_SECRET": secrets.token_urlsafe(32),
            "API_KEY": secrets.token_urlsafe(16),
            "DB_PASSWORD": secrets.token_urlsafe(16),
            "REDIS_PASSWORD": secrets.token_urlsafe(16),
        }

    def create_env_production(self, secrets_dict: Dict[str, str]) -> None:
        """Cria arquivo .env.production com variáveis seguras."""
        env_content = f"""# ========================================================
# Sistema Impressao 3D v4.0 - Producao
# Gerado automaticamente pelo setup_production.py
# ========================================================

# AMBIENTE
ENVIRONMENT=production
DEBUG=False
LOG_LEVEL=INFO

# SEGURANÇA
SECRET_KEY={secrets_dict['SECRET_KEY']}
JWT_SECRET={secrets_dict['JWT_SECRET']}
API_KEY={secrets_dict['API_KEY']}
JWT_EXPIRATION_HOURS=12

# DATABASE (Render provisiona automaticamente)
# Formato: postgresql://user:password@host:5432/database
DATABASE_URL=postgresql://appuser:{secrets_dict['DB_PASSWORD']}@localhost:5432/impressao3d
DATABASE_POOL_SIZE=20
DATABASE_ECHO=False

# CACHE (Render provisiona automaticamente)
# Formato: redis://:password@host:6379/0
REDIS_URL=redis://:{secrets_dict['REDIS_PASSWORD']}@localhost:6379/0
REDIS_MAX_CONNECTIONS=50
CACHE_TTL=3600

# API
API_HOST=0.0.0.0
API_PORT=8000
WORKERS=4
RELOAD=False
TIMEOUT=120

# CORS
CORS_ENABLED=True
CORS_ORIGINS=["https://seu-dominio.com", "http://localhost:3000"]
CORS_CREDENTIALS=True
CORS_METHODS=["GET", "POST", "PUT", "DELETE", "OPTIONS"]
CORS_HEADERS=["*"]

# RATE LIMITING
RATE_LIMIT_ENABLED=True
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_PERIOD=60

# AUTENTICAÇÃO
AUTH_ENABLED=True
2FA_ENABLED=True
SESSION_TIMEOUT_HOURS=24
PASSWORD_MIN_LENGTH=8

# EMAIL (Opcional)
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=seu-email@gmail.com
SMTP_PASSWORD=sua-senha-app
EMAIL_FROM=noreply@impressao3d.com

# STORAGE (AWS S3 ou Google Cloud)
STORAGE_TYPE=local
AWS_ACCESS_KEY_ID=
AWS_SECRET_ACCESS_KEY=
AWS_S3_BUCKET=
GCS_PROJECT_ID=
GCS_BUCKET=

# MONITORAMENTO
SENTRY_DSN=
PROMETHEUS_ENABLED=True
JAEGER_ENABLED=True
JAEGER_HOST=localhost
JAEGER_PORT=6831

# LOGGING
LOG_FORMAT=json
LOG_FILE=/tmp/impressao3d.log
LOG_ROTATION=daily
LOG_RETENTION_DAYS=30

# FEATURES
FEATURE_BLOCKCHAIN=True
FEATURE_ML_PREDICTION=True
FEATURE_WEBRTC=True
FEATURE_PWA=True
FEATURE_GRAPHQL=True

# INTERNACIONALIZAÇÃO
DEFAULT_LANGUAGE=pt-BR
SUPPORTED_LANGUAGES=["pt-BR", "en", "es"]

# VERSÃO
API_VERSION=4.0.0
BUILD_DATE=$(date -u +%Y-%m-%dT%H:%M:%SZ)

# DESENVOLVIMENTO (somente local)
# TESTING=False
# PROFILE=False
# MOCK_DATABASE=False

# ========================================================
# AVISO: Nao compartilhe este arquivo
# AVISO: Mantenha seguro - Contem credenciais
# ========================================================
"""
        self.env_file.write_text(env_content, encoding='utf-8')
        print(f"✅ Arquivo .env.production criado: {self.env_file}")

    def create_render_yaml(self) -> None:
        """Cria render.yaml para deploy automático no Render."""
        render_config = """# Render.com Configuration
# Deploy automatico quando fazer push para GitHub

services:
  - type: web
    name: impressao3d-api
    env: python
    region: sao-paulo  # Escolha a região mais próxima
    plan: free

    # Build
    buildCommand: pip install -r requirements.txt
    startCommand: uvicorn api_p3_integration:app --host 0.0.0.0 --port $PORT

    # Health checks
    healthCheckPath: /health/live
    healthCheckInterval: 30
    healthCheckTimeout: 5

    # Auto-deploy
    autoDeploy: true

    # Environment
    envVars:
      - key: ENVIRONMENT
        value: production
      - key: LOG_LEVEL
        value: INFO
      - key: WORKERS
        value: 4
      - key: TIMEOUT
        value: 120
      - key: API_PORT
        sync: false

  - type: pserv
    name: impressao3d-db
    plan: free
    ipAllowList: []

  - type: redis
    name: impressao3d-cache
    plan: free
    maxmemoryPolicy: allkeys-lru
"""
        self.render_config.write_text(render_config, encoding='utf-8')
        print(f"✅ Arquivo render.yaml criado: {self.render_config}")

    def create_docker_compose_prod(self) -> None:
        """Cria docker-compose para produção."""
        compose_content = """version: '3.9'

services:
  api:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: impressao3d-api
    environment:
      ENVIRONMENT: production
      DATABASE_URL: postgresql://appuser:${DB_PASSWORD}@db:5432/impressao3d
      REDIS_URL: redis://:${REDIS_PASSWORD}@cache:6379/0
      SECRET_KEY: ${SECRET_KEY}
    ports:
      - "8000:8000"
    depends_on:
      db:
        condition: service_healthy
      cache:
        condition: service_healthy
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health/live"]
      interval: 30s
      timeout: 10s
      retries: 3
    restart: unless-stopped
    networks:
      - impressao3d
    volumes:
      - ./logs:/app/logs
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  db:
    image: postgres:15-alpine
    container_name: impressao3d-db
    environment:
      POSTGRES_USER: appuser
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_DB: impressao3d
      POSTGRES_INITDB_ARGS: "--encoding=UTF8 --locale=C"
    ports:
      - "5432:5432"
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U appuser"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped
    networks:
      - impressao3d
    volumes:
      - db_data:/var/lib/postgresql/data
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  cache:
    image: redis:7-alpine
    container_name: impressao3d-cache
    command: redis-server --requirepass ${REDIS_PASSWORD}
    ports:
      - "6379:6379"
    healthcheck:
      test: ["CMD", "redis-cli", "-a", "${REDIS_PASSWORD}", "ping"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped
    networks:
      - impressao3d
    volumes:
      - redis_data:/data
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

  nginx:
    image: nginx:alpine
    container_name: impressao3d-nginx
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - api
    restart: unless-stopped
    networks:
      - impressao3d
    logging:
      driver: "json-file"
      options:
        max-size: "10m"
        max-file: "3"

volumes:
  db_data:
    driver: local
  redis_data:
    driver: local

networks:
  impressao3d:
    driver: bridge
"""
        docker_compose = self.project_root / "docker-compose.prod.yml"
        docker_compose.write_text(compose_content, encoding='utf-8')
        print(f"✅ Arquivo docker-compose.prod.yml criado: {docker_compose}")

    def test_docker_build(self) -> bool:
        """Testa se o Docker build funciona."""
        print("\n🔨 Testando Docker build...")
        try:
            result = subprocess.run(
                ["docker", "build", "-t", "impressao3d:4.0.0-test", "."],
                cwd=self.project_root,
                capture_output=True,
                timeout=300
            )
            if result.returncode == 0:
                print("✅ Docker build bem-sucedido!")
                return True
            else:
                print(f"❌ Docker build falhou: {result.stderr.decode()}")
                return False
        except FileNotFoundError:
            print("⚠️  Docker não instalado. Pulando teste.")
            return True

    def setup_local(self) -> None:
        """Setup para ambiente local com Docker."""
        print("\n🐳 Setup LOCAL com Docker...")
        self.create_env_production(self.generate_secrets())
        self.create_docker_compose_prod()

        print("\n📋 Próximos passos para local:")
        print("  1. Copiar variáveis de .env.production para .env")
        print("  2. docker-compose -f docker-compose.prod.yml up -d")
        print("  3. curl http://localhost:8000/health/live")

    def setup_render(self) -> None:
        """Setup para Render.com."""
        print("\n🌐 Setup RENDER.COM...")
        secrets_dict = self.generate_secrets()
        self.create_env_production(secrets_dict)
        self.create_render_yaml()

        print("\n📋 Variáveis para Render (copie estas):")
        print("=" * 60)
        for key, value in secrets_dict.items():
            print(f"  {key}: {value}")
        print("=" * 60)

        print("\n📝 Próximos passos para Render:")
        print("  1. Ir para https://render.com")
        print("  2. Sign in com GitHub")
        print("  3. New Web Service → Select Projeto_de_Impress-o-3D")
        print("  4. Configure Dockerfile as build/start commands")
        print("  5. Add Environment Variables (veja acima)")
        print("  6. Create PostgreSQL Database")
        print("  7. Create Redis Service")
        print("  8. Deploy!")

    def full_setup(self) -> None:
        """Setup completo com verificações."""
        print("\n" + "=" * 60)
        print("🚀 SETUP COMPLETO SISTEMA IMPRESSÃO 3D v4.0")
        print("=" * 60)

        secrets_dict = self.generate_secrets()
        self.create_env_production(secrets_dict)
        self.create_docker_compose_prod()
        self.create_render_yaml()

        # Test Docker if available
        self.test_docker_build()

        print("\n" + "=" * 60)
        print("✅ SETUP COMPLETO!")
        print("=" * 60)

        print("\n📂 Arquivos criados:")
        print(f"  ✅ .env.production")
        print(f"  ✅ docker-compose.prod.yml")
        print(f"  ✅ render.yaml")

        print("\n🎯 PRÓXIMOS PASSOS:")
        print("  1. Revisar .env.production")
        print("  2. Escolher deploy:")
        print("     • LOCAL: docker-compose -f docker-compose.prod.yml up")
        print("     • RENDER: render_deploy.sh")

        print("\n📚 Documentação disponível:")
        print("  • QUICK_START.md")
        print("  • DEPLOY_INSTRUCTIONS.md")
        print("  • PRODUCTION_READY.md")


def main():
    parser = argparse.ArgumentParser(
        description="Setup automático para produção"
    )
    parser.add_argument(
        "--local",
        action="store_true",
        help="Setup local com Docker"
    )
    parser.add_argument(
        "--render",
        action="store_true",
        help="Setup para Render.com"
    )

    args = parser.parse_args()
    setup = ProductionSetup()

    if args.local:
        setup.setup_local()
    elif args.render:
        setup.setup_render()
    else:
        setup.full_setup()


if __name__ == "__main__":
    main()
