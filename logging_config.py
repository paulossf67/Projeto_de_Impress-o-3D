"""
Logging Estruturado - Production Ready

Logging completo com suporte a ELK, JSON e múltiplos handlers.
"""

import logging
import logging.handlers
import json
from pathlib import Path
from datetime import datetime
from typing import Dict, Any
import sys


class JSONFormatter(logging.Formatter):
    """Formatter que output em JSON."""

    def format(self, record: logging.LogRecord) -> str:
        """Formata log como JSON."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
            "module": record.module,
            "function": record.funcName,
            "line": record.lineno,
        }

        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        if hasattr(record, "extra_data"):
            log_data.update(record.extra_data)

        return json.dumps(log_data)


class StructuredLogger:
    """Logger estruturado com múltiplos handlers."""

    def __init__(self, name: str, log_dir: str = "logs"):
        """
        Args:
            name: Nome do logger
            log_dir: Diretório para arquivos de log
        """
        self.name = name
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(exist_ok=True)

        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

        # Remover handlers existentes
        self.logger.handlers.clear()

        # Adicionar handlers
        self._setup_handlers()

    def _setup_handlers(self):
        """Configura handlers de log."""

        # 1. Console Handler (INFO+)
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        console_handler.setFormatter(console_formatter)
        self.logger.addHandler(console_handler)

        # 2. File Handler - Debug (todos os logs)
        debug_file = self.log_dir / f"{self.name}_debug.log"
        debug_handler = logging.handlers.RotatingFileHandler(
            debug_file,
            maxBytes=10 * 1024 * 1024,  # 10MB
            backupCount=5
        )
        debug_handler.setLevel(logging.DEBUG)
        debug_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        debug_handler.setFormatter(debug_formatter)
        self.logger.addHandler(debug_handler)

        # 3. File Handler - JSON (para ELK)
        json_file = self.log_dir / f"{self.name}_json.log"
        json_handler = logging.handlers.RotatingFileHandler(
            json_file,
            maxBytes=10 * 1024 * 1024,
            backupCount=5
        )
        json_handler.setLevel(logging.INFO)
        json_handler.setFormatter(JSONFormatter())
        self.logger.addHandler(json_handler)

        # 4. Error File Handler
        error_file = self.log_dir / f"{self.name}_errors.log"
        error_handler = logging.FileHandler(error_file)
        error_handler.setLevel(logging.ERROR)
        error_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s\n%(exc_info)s'
        )
        error_handler.setFormatter(error_formatter)
        self.logger.addHandler(error_handler)

    def debug(self, message: str, extra: Dict[str, Any] = None):
        """Log debug."""
        self._log_with_extra(logging.DEBUG, message, extra)

    def info(self, message: str, extra: Dict[str, Any] = None):
        """Log info."""
        self._log_with_extra(logging.INFO, message, extra)

    def warning(self, message: str, extra: Dict[str, Any] = None):
        """Log warning."""
        self._log_with_extra(logging.WARNING, message, extra)

    def error(self, message: str, extra: Dict[str, Any] = None, exc_info=False):
        """Log error."""
        self._log_with_extra(logging.ERROR, message, extra)
        if exc_info:
            self.logger.exception(message)

    def critical(self, message: str, extra: Dict[str, Any] = None):
        """Log critical."""
        self._log_with_extra(logging.CRITICAL, message, extra)

    def _log_with_extra(self, level: int, message: str, extra: Dict[str, Any] = None):
        """Log com dados extras."""
        record = self.logger.makeRecord(
            self.name, level, "", 0, message, (), None
        )

        if extra:
            record.extra_data = extra

        self.logger.handle(record)


# ============================================================================
# LOGGERS GLOBAIS
# ============================================================================

logger_app = StructuredLogger("app")
logger_api = StructuredLogger("api")
logger_db = StructuredLogger("database")
logger_ml = StructuredLogger("ml")
logger_sync = StructuredLogger("sync")


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================

def log_request(method: str, path: str, status: int, duration_ms: float):
    """Log de requisição HTTP."""
    logger_api.info(
        f"HTTP {method} {path} -> {status}",
        extra={
            "type": "http_request",
            "method": method,
            "path": path,
            "status": status,
            "duration_ms": duration_ms
        }
    )


def log_database_operation(operation: str, table: str, duration_ms: float, rows: int = 0):
    """Log de operação de banco."""
    logger_db.info(
        f"Database {operation} on {table}",
        extra={
            "type": "database_operation",
            "operation": operation,
            "table": table,
            "duration_ms": duration_ms,
            "rows_affected": rows
        }
    )


def log_ml_prediction(model: str, input_data: Dict, output_data: Dict, confidence: float):
    """Log de predição ML."""
    logger_ml.info(
        f"ML prediction: {model}",
        extra={
            "type": "ml_prediction",
            "model": model,
            "confidence": confidence,
            "input": input_data,
            "output": output_data
        }
    )


def log_error_detailed(error: Exception, context: Dict = None):
    """Log detalhado de erro."""
    logger_app.error(
        f"Error: {str(error)}",
        extra={
            "type": "error",
            "error_type": type(error).__name__,
            "context": context or {}
        },
        exc_info=True
    )


def log_performance_metric(metric_name: str, value: float, unit: str = "ms"):
    """Log de métrica de performance."""
    logger_app.info(
        f"Performance metric: {metric_name} = {value}{unit}",
        extra={
            "type": "performance_metric",
            "metric_name": metric_name,
            "value": value,
            "unit": unit
        }
    )


def log_sync_operation(source: str, dest: str, status: str, files_count: int = 0):
    """Log de operação de sincronização."""
    logger_sync.info(
        f"Sync {source} -> {dest}: {status}",
        extra={
            "type": "sync_operation",
            "source": source,
            "destination": dest,
            "status": status,
            "files_count": files_count
        }
    )


# ============================================================================
# MIDDLEWARE PARA FASTAPI
# ============================================================================

class LoggingMiddleware:
    """Middleware para logging de requisições HTTP."""

    def __init__(self, app):
        """
        Args:
            app: Aplicação FastAPI
        """
        self.app = app

    async def __call__(self, scope, receive, send):
        """ASGI middleware."""
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        import time

        start_time = time.time()
        method = scope.get("method", "")
        path = scope.get("path", "")

        # Wrapper para capturar status
        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                status = message["status"]
                duration = (time.time() - start_time) * 1000
                log_request(method, path, status, duration)

            await send(message)

        await self.app(scope, receive, send_wrapper)


# ============================================================================
# HEALTH CHECK LOGGING
# ============================================================================

def log_health_check(component: str, status: str, details: Dict = None):
    """Log de health check."""
    logger_app.info(
        f"Health check: {component} = {status}",
        extra={
            "type": "health_check",
            "component": component,
            "status": status,
            "details": details or {}
        }
    )


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("LOGGING ESTRUTURADO - TESTE")
    print("="*70)

    # Testar logger
    logger_app.info("Aplicação iniciada")
    logger_app.debug("Debug message", extra={"user_id": 123})
    logger_app.warning("Warning message")

    # Log de requisição
    log_request("GET", "/api/modelos", 200, 45.3)

    # Log de DB
    log_database_operation("SELECT", "modelos", 23.5, 10)

    # Log de ML
    log_ml_prediction(
        "preditor_tempo",
        {"tamanho": 0.05, "dentes": 20},
        {"tempo": 2.5},
        0.85
    )

    # Log de performance
    log_performance_metric("query_time", 15.3, "ms")

    # Log de sync
    log_sync_operation("local", "s3", "success", 5)

    # Log de health check
    log_health_check("database", "ok", {"connection": "active"})

    print("\n✓ Logs gravados em: logs/")
    print("✓ Verfique: logs/app_debug.log e logs/app_json.log")
    print("="*70 + "\n")
