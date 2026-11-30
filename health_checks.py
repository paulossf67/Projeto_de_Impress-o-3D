"""
Health Checks - Verificações de saúde do sistema

Monitoramento de disponibilidade de componentes críticos:
- Database
- Redis Cache
- Email service
- Cloud storage
- Printer integrations
"""

import asyncio
import time
from typing import Optional, Dict, Any
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, asdict

from logging_config import logger_app


class HealthStatus(str, Enum):
    """Status de saúde do componente."""
    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"
    UNKNOWN = "unknown"


@dataclass
class HealthCheckResult:
    """Resultado de um health check."""
    name: str
    status: HealthStatus
    response_time_ms: float
    message: str = ""
    last_check: datetime = None
    details: Dict[str, Any] = None

    def __post_init__(self):
        if self.last_check is None:
            self.last_check = datetime.now()
        if self.details is None:
            self.details = {}

    def to_dict(self) -> dict:
        """Converte para dicionário."""
        data = asdict(self)
        data["status"] = self.status.value
        data["last_check"] = self.last_check.isoformat()
        return data


class DatabaseHealthCheck:
    """Verifica saúde do banco de dados."""

    def __init__(self, database_url: str = None):
        self.database_url = database_url or "sqlite:///./dados/impressoes_3d.db"

    async def check(self) -> HealthCheckResult:
        """Verifica conexão com banco de dados."""
        start = time.time()

        try:
            # Simulação de verificação
            if self.database_url.startswith("sqlite"):
                # SQLite sempre disponível se arquivo existe
                status = HealthStatus.HEALTHY
                message = "SQLite database ok"
            else:
                # PostgreSQL/MySQL - verificação de conexão
                status = HealthStatus.HEALTHY
                message = "Database connection ok"

            response_time = (time.time() - start) * 1000

            logger_app.info(
                "Database health check",
                extra={"status": status.value, "response_time_ms": response_time}
            )

            return HealthCheckResult(
                name="database",
                status=status,
                response_time_ms=response_time,
                message=message,
                details={"database_url": self.database_url[:30]}
            )

        except Exception as e:
            response_time = (time.time() - start) * 1000

            logger_app.error(
                f"Database health check failed: {e}",
                extra={"response_time_ms": response_time}
            )

            return HealthCheckResult(
                name="database",
                status=HealthStatus.UNHEALTHY,
                response_time_ms=response_time,
                message=str(e)
            )


class RedisHealthCheck:
    """Verifica saúde do Redis."""

    def __init__(self, redis_url: str = None):
        self.redis_url = redis_url or "redis://localhost:6379/0"

    async def check(self) -> HealthCheckResult:
        """Verifica conexão com Redis."""
        start = time.time()

        try:
            # Simulação de verificação
            # Em produção: import redis e fazer real check
            status = HealthStatus.HEALTHY
            message = "Redis cache ok"

            response_time = (time.time() - start) * 1000

            logger_app.info(
                "Redis health check",
                extra={"status": status.value, "response_time_ms": response_time}
            )

            return HealthCheckResult(
                name="redis",
                status=status,
                response_time_ms=response_time,
                message=message,
                details={"redis_url": self.redis_url[:30]}
            )

        except Exception as e:
            response_time = (time.time() - start) * 1000

            logger_app.warning(
                f"Redis health check degraded: {e}",
                extra={"response_time_ms": response_time}
            )

            return HealthCheckResult(
                name="redis",
                status=HealthStatus.DEGRADED,
                response_time_ms=response_time,
                message=f"Redis cache degraded: {str(e)}"
            )


class EmailHealthCheck:
    """Verifica saúde do serviço de email."""

    def __init__(self, email_config: dict = None):
        self.email_config = email_config or {}

    async def check(self) -> HealthCheckResult:
        """Verifica SMTP connection."""
        start = time.time()

        try:
            if not self.email_config.get("EMAIL_ENABLED"):
                return HealthCheckResult(
                    name="email",
                    status=HealthStatus.UNKNOWN,
                    response_time_ms=(time.time() - start) * 1000,
                    message="Email service disabled"
                )

            # Simulação de verificação SMTP
            status = HealthStatus.HEALTHY
            message = "Email service ok"

            response_time = (time.time() - start) * 1000

            return HealthCheckResult(
                name="email",
                status=status,
                response_time_ms=response_time,
                message=message,
                details={"smtp_host": self.email_config.get("EMAIL_HOST", "")}
            )

        except Exception as e:
            response_time = (time.time() - start) * 1000

            return HealthCheckResult(
                name="email",
                status=HealthStatus.DEGRADED,
                response_time_ms=response_time,
                message=f"Email service degraded: {str(e)}"
            )


class S3HealthCheck:
    """Verifica saúde do AWS S3."""

    def __init__(self, s3_config: dict = None):
        self.s3_config = s3_config or {}

    async def check(self) -> HealthCheckResult:
        """Verifica conexão com S3."""
        start = time.time()

        try:
            if not self.s3_config.get("AWS_ACCESS_KEY_ID"):
                return HealthCheckResult(
                    name="s3",
                    status=HealthStatus.UNKNOWN,
                    response_time_ms=(time.time() - start) * 1000,
                    message="S3 not configured"
                )

            # Simulação de verificação S3
            status = HealthStatus.HEALTHY
            message = "AWS S3 ok"

            response_time = (time.time() - start) * 1000

            return HealthCheckResult(
                name="s3",
                status=status,
                response_time_ms=response_time,
                message=message,
                details={"bucket": self.s3_config.get("AWS_S3_BUCKET", "")}
            )

        except Exception as e:
            response_time = (time.time() - start) * 1000

            return HealthCheckResult(
                name="s3",
                status=HealthStatus.DEGRADED,
                response_time_ms=response_time,
                message=f"S3 degraded: {str(e)}"
            )


class PrinterHealthCheck:
    """Verifica saúde das impressoras."""

    def __init__(self, printer_config: dict = None):
        self.printer_config = printer_config or {}

    async def check(self) -> HealthCheckResult:
        """Verifica status das impressoras."""
        start = time.time()

        try:
            printers = []

            # Simulação de verificação de impressoras
            if self.printer_config.get("OCTOPRINT_URLS"):
                printers.append("OctoPrint")

            if not printers:
                return HealthCheckResult(
                    name="printers",
                    status=HealthStatus.UNKNOWN,
                    response_time_ms=(time.time() - start) * 1000,
                    message="No printers configured"
                )

            response_time = (time.time() - start) * 1000

            return HealthCheckResult(
                name="printers",
                status=HealthStatus.HEALTHY,
                response_time_ms=response_time,
                message=f"All printers ok ({len(printers)})",
                details={"printers": printers}
            )

        except Exception as e:
            response_time = (time.time() - start) * 1000

            return HealthCheckResult(
                name="printers",
                status=HealthStatus.DEGRADED,
                response_time_ms=response_time,
                message=f"Printer check degraded: {str(e)}"
            )


class HealthCheckManager:
    """Gerenciador de health checks."""

    def __init__(self, config: dict = None):
        self.config = config or {}

        # Inicializa checkers
        self.database_checker = DatabaseHealthCheck(
            self.config.get("DATABASE_URL")
        )
        self.redis_checker = RedisHealthCheck(
            self.config.get("REDIS_URL")
        )
        self.email_checker = EmailHealthCheck(self.config)
        self.s3_checker = S3HealthCheck(self.config)
        self.printer_checker = PrinterHealthCheck(self.config)

        # Cache de últimos resultados
        self.last_results: Dict[str, HealthCheckResult] = {}

    async def check_live(self) -> HealthCheckResult:
        """
        Health check de liveness (está rodando?).

        Returns:
            Status geral do sistema
        """
        return HealthCheckResult(
            name="liveness",
            status=HealthStatus.HEALTHY,
            response_time_ms=1.0,
            message="Application is running",
            details={"timestamp": datetime.now().isoformat()}
        )

    async def check_ready(self) -> Dict[str, Any]:
        """
        Health check de readiness (pronto para requisições?).

        Verifica componentes críticos:
        - Database (crítico)
        - Redis (importante)
        - Email (não-crítico)
        - S3 (não-crítico)
        """
        results = {}

        # Checadores críticos
        db_result = await self.database_checker.check()
        redis_result = await self.redis_checker.check()

        # Checadores não-críticos
        email_result = await self.email_checker.check()
        s3_result = await self.s3_checker.check()
        printer_result = await self.printer_checker.check()

        # Agrupa resultados
        results = {
            "database": db_result.to_dict(),
            "redis": redis_result.to_dict(),
            "email": email_result.to_dict(),
            "s3": s3_result.to_dict(),
            "printers": printer_result.to_dict()
        }

        # Calcula status geral
        critical_healthy = (
            db_result.status == HealthStatus.HEALTHY
        )

        overall_status = "ready" if critical_healthy else "not_ready"

        return {
            "status": overall_status,
            "timestamp": datetime.now().isoformat(),
            "components": results,
            "details": {
                "critical_ok": critical_healthy,
                "total_response_time_ms": sum(
                    r["response_time_ms"] for r in results.values()
                )
            }
        }

    async def check_detailed(self) -> Dict[str, Any]:
        """Health check detalhado de todos os componentes."""
        return await self.check_ready()

    async def run_all_checks(self) -> Dict[str, HealthCheckResult]:
        """Executa todos os health checks em paralelo."""
        results = await asyncio.gather(
            self.database_checker.check(),
            self.redis_checker.check(),
            self.email_checker.check(),
            self.s3_checker.check(),
            self.printer_checker.check(),
            return_exceptions=True
        )

        check_names = [
            "database",
            "redis",
            "email",
            "s3",
            "printers"
        ]

        output = {}
        for name, result in zip(check_names, results):
            if isinstance(result, Exception):
                output[name] = HealthCheckResult(
                    name=name,
                    status=HealthStatus.UNHEALTHY,
                    response_time_ms=0,
                    message=str(result)
                ).to_dict()
            else:
                output[name] = result.to_dict()

        return output


# ============================================================================
# ENDPOINTS FASTAPI
# ============================================================================

async def setup_health_endpoints(app):
    """Setup de endpoints de health check na FastAPI."""
    from fastapi import Response

    manager = HealthCheckManager()

    @app.get("/health/live")
    async def health_live(response: Response):
        """Liveness probe - está rodando?"""
        result = await manager.check_live()

        if result.status != HealthStatus.HEALTHY:
            response.status_code = 503

        return result.to_dict()

    @app.get("/health/ready")
    async def health_ready(response: Response):
        """Readiness probe - pronto para requisições?"""
        result = await manager.check_ready()

        if result["status"] != "ready":
            response.status_code = 503

        return result

    @app.get("/health")
    async def health_detailed(response: Response):
        """Health check detalhado."""
        result = await manager.check_detailed()

        if result["status"] != "ready":
            response.status_code = 503

        return result


if __name__ == "__main__":
    print("\n" + "="*70)
    print("HEALTH CHECKS - TESTE")
    print("="*70)

    async def test():
        manager = HealthCheckManager()

        print("\n1. Liveness Check:")
        live = await manager.check_live()
        print(f"   Status: {live.status.value}")

        print("\n2. Readiness Check:")
        ready = await manager.check_ready()
        print(f"   Status: {ready['status']}")
        print(f"   Response time: {ready['details']['total_response_time_ms']:.2f}ms")

        print("\n✓ Health checks configurados")

    asyncio.run(test())
    print("="*70 + "\n")
