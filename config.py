"""
Gerenciamento de Configuração - Production Ready

Suporte .env, múltiplos ambientes, secrets management.
"""

import os
from pathlib import Path
from typing import Optional, Dict, Any
from enum import Enum
import json


class Environment(str, Enum):
    """Ambientes suportados."""
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"
    TESTING = "testing"


class Config:
    """Configurações da aplicação."""

    # Ambiente
    ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development")
    DEBUG: bool = ENVIRONMENT == "development"

    # Aplicação
    APP_NAME: str = "Sistema de Impressão 3D"
    APP_VERSION: str = "2.5.0"
    API_PREFIX: str = "/api"
    API_TITLE: str = "Sistema 3D API"

    # Servidor
    HOST: str = os.getenv("HOST", "0.0.0.0")
    PORT: int = int(os.getenv("PORT", "8000"))
    WORKERS: int = int(os.getenv("WORKERS", "4"))
    RELOAD: bool = DEBUG

    # Banco de Dados
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "sqlite:///./dados/impressoes_3d.db"
    )
    DATABASE_POOL_SIZE: int = int(os.getenv("DATABASE_POOL_SIZE", "10"))
    DATABASE_MAX_OVERFLOW: int = int(os.getenv("DATABASE_MAX_OVERFLOW", "20"))

    # Cache
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    CACHE_TTL: int = int(os.getenv("CACHE_TTL", "3600"))

    # JWT
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change-me-in-production")
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24

    # CORS
    CORS_ORIGINS: list = json.loads(
        os.getenv("CORS_ORIGINS", '["http://localhost:3000", "http://localhost:8501"]')
    )

    # Rate Limiting
    RATE_LIMIT_ENABLED: bool = os.getenv("RATE_LIMIT_ENABLED", "true").lower() == "true"
    RATE_LIMIT_REQUESTS: int = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
    RATE_LIMIT_WINDOW: int = int(os.getenv("RATE_LIMIT_WINDOW", "60"))

    # Logging
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO" if DEBUG else "WARNING")
    LOG_DIR: str = os.getenv("LOG_DIR", "logs")

    # Email
    EMAIL_ENABLED: bool = os.getenv("EMAIL_ENABLED", "true").lower() == "true"
    EMAIL_HOST: str = os.getenv("EMAIL_HOST", "smtp.gmail.com")
    EMAIL_PORT: int = int(os.getenv("EMAIL_PORT", "587"))
    EMAIL_USER: str = os.getenv("EMAIL_USER", "")
    EMAIL_PASSWORD: str = os.getenv("EMAIL_PASSWORD", "")
    EMAIL_FROM: str = os.getenv("EMAIL_FROM", "noreply@impressao3d.com")

    # Cloud Storage
    AWS_ACCESS_KEY_ID: Optional[str] = os.getenv("AWS_ACCESS_KEY_ID")
    AWS_SECRET_ACCESS_KEY: Optional[str] = os.getenv("AWS_SECRET_ACCESS_KEY")
    AWS_S3_BUCKET: str = os.getenv("AWS_S3_BUCKET", "impressao3d-backups")
    AWS_REGION: str = os.getenv("AWS_REGION", "us-east-1")

    # Google Cloud
    GOOGLE_DRIVE_ENABLED: bool = os.getenv("GOOGLE_DRIVE_ENABLED", "false").lower() == "true"
    GOOGLE_CREDENTIALS_PATH: str = os.getenv("GOOGLE_CREDENTIALS_PATH", "dados/google_creds.json")

    # OctoPrint
    OCTOPRINT_URLS: Dict[str, str] = json.loads(
        os.getenv("OCTOPRINT_URLS", "{}")
    )
    OCTOPRINT_API_KEYS: Dict[str, str] = json.loads(
        os.getenv("OCTOPRINT_API_KEYS", "{}")
    )

    # Slicer
    SLICER_EXECUTABLE: Optional[str] = os.getenv("SLICER_EXECUTABLE")
    SLICER_TYPE: str = os.getenv("SLICER_TYPE", "PrusaSlicer")

    # Features
    FEATURES: Dict[str, bool] = {
        "mobile_api": os.getenv("FEATURE_MOBILE_API", "true").lower() == "true",
        "websockets": os.getenv("FEATURE_WEBSOCKETS", "true").lower() == "true",
        "ml_predictions": os.getenv("FEATURE_ML_PREDICTIONS", "true").lower() == "true",
        "cloud_sync": os.getenv("FEATURE_CLOUD_SYNC", "true").lower() == "true",
        "email_notifications": EMAIL_ENABLED,
    }

    # Security
    SECURITY_HEADERS_ENABLED: bool = True
    HTTPS_REDIRECT_ENABLED: bool = not DEBUG

    @classmethod
    def load_env_file(cls, env_path: str = ".env"):
        """Carrega arquivo .env."""
        env_file = Path(env_path)

        if env_file.exists():
            with open(env_file) as f:
                for line in f:
                    if line.startswith("#") or not line.strip():
                        continue

                    key, value = line.strip().split("=", 1)
                    os.environ[key] = value

    @classmethod
    def get_database_url(cls) -> str:
        """Obtém URL do banco de dados."""
        if cls.DATABASE_URL.startswith("sqlite"):
            # Criar diretório se necessário
            db_path = Path(cls.DATABASE_URL.replace("sqlite:///./", ""))
            db_path.parent.mkdir(parents=True, exist_ok=True)

        return cls.DATABASE_URL

    @classmethod
    def validate(cls) -> bool:
        """Valida configurações críticas."""
        errors = []

        # Validar ambiente
        if cls.ENVIRONMENT not in [e.value for e in Environment]:
            errors.append(f"ENVIRONMENT inválido: {cls.ENVIRONMENT}")

        # Validar production
        if cls.ENVIRONMENT == "production":
            if cls.SECRET_KEY == "change-me-in-production":
                errors.append("SECRET_KEY deve ser alterado em produção")

            if cls.DEBUG:
                errors.append("DEBUG não deve estar ativado em produção")

            if not cls.HTTPS_REDIRECT_ENABLED:
                errors.append("HTTPS_REDIRECT deve estar ativado em produção")

        if errors:
            print("❌ Erros de configuração:")
            for error in errors:
                print(f"  - {error}")
            return False

        print("✓ Configurações validadas")
        return True

    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Retorna configurações como dicionário (sem secrets)."""
        return {
            "environment": cls.ENVIRONMENT,
            "debug": cls.DEBUG,
            "app_name": cls.APP_NAME,
            "app_version": cls.APP_VERSION,
            "host": cls.HOST,
            "port": cls.PORT,
            "database_url": cls.DATABASE_URL[:50] + "..." if len(cls.DATABASE_URL) > 50 else cls.DATABASE_URL,
            "features": cls.FEATURES,
        }


class ConfigDevelopment(Config):
    """Configurações de desenvolvimento."""
    ENVIRONMENT = "development"
    DEBUG = True
    LOG_LEVEL = "DEBUG"


class ConfigStaging(Config):
    """Configurações de staging."""
    ENVIRONMENT = "staging"
    DEBUG = False
    LOG_LEVEL = "INFO"


class ConfigProduction(Config):
    """Configurações de produção."""
    ENVIRONMENT = "production"
    DEBUG = False
    LOG_LEVEL = "WARNING"
    HTTPS_REDIRECT_ENABLED = True


class ConfigTesting(Config):
    """Configurações de testes."""
    ENVIRONMENT = "testing"
    DATABASE_URL = "sqlite:///:memory:"
    REDIS_URL = "redis://localhost:6379/1"
    LOG_LEVEL = "ERROR"


def get_config() -> Config:
    """Obtém configurações apropriadas."""
    env = os.getenv("ENVIRONMENT", "development")

    configs = {
        "development": ConfigDevelopment,
        "staging": ConfigStaging,
        "production": ConfigProduction,
        "testing": ConfigTesting,
    }

    config_class = configs.get(env, ConfigDevelopment)
    return config_class()


# Instância global
config = get_config()


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("CONFIGURAÇÃO - TESTE")
    print("="*70)

    print(f"\nAmbiente: {config.ENVIRONMENT}")
    print(f"Debug: {config.DEBUG}")
    print(f"Versão: {config.APP_VERSION}")
    print(f"Banco de dados: {config.DATABASE_URL}")
    print(f"Log level: {config.LOG_LEVEL}")

    print("\nFeatures habilitadas:")
    for feature, enabled in config.FEATURES.items():
        status = "✓" if enabled else "✗"
        print(f"  {status} {feature}")

    print("\nConfigurações:")
    import json
    print(json.dumps(config.to_dict(), indent=2))

    print(f"\nValidação: {config.validate()}")
    print("="*70 + "\n")
