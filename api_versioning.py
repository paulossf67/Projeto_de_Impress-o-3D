"""
API Versionamento - Suporte multi-versão com deprecação

Permite manter múltiplas versões da API simultaneamente com
transição gradual e deprecação controlada.
"""

from enum import Enum
from typing import Optional, Callable, Any
from datetime import datetime
from functools import wraps
from fastapi import APIRouter, Header, Response
from logging_config import logger_app


class APIVersion(str, Enum):
    """Versões suportadas da API."""
    V1 = "v1"
    V2 = "v2"


class VersionDeprecation:
    """Gerencia informações de deprecação."""

    def __init__(
        self,
        version: str,
        deprecated_at: datetime,
        sunset_at: Optional[datetime] = None,
        replacement: Optional[str] = None,
        message: Optional[str] = None
    ):
        self.version = version
        self.deprecated_at = deprecated_at
        self.sunset_at = sunset_at
        self.replacement = replacement
        self.message = message or f"API version {version} is deprecated"


class APIVersionManager:
    """Gerenciador de versões de API."""

    # Mapeamento de versões e suas informações
    VERSIONS = {
        "v1": {
            "status": "deprecated",
            "deprecated_at": datetime(2026, 11, 1),
            "sunset_at": datetime(2027, 5, 1),
            "replacement": "v2",
            "message": "API v1 será descontinuada em Maio de 2027. Migre para v2."
        },
        "v2": {
            "status": "current",
            "deprecated_at": None,
            "sunset_at": None,
            "replacement": None,
            "message": None
        }
    }

    # Endpoints por versão
    ENDPOINTS = {
        "v1": [
            "/modelos",
            "/impressoes",
            "/presets",
            "/alertas"
        ],
        "v2": [
            "/modelos",
            "/impressoes",
            "/presets",
            "/alertas",
            "/health",
            "/search"
        ]
    }

    @staticmethod
    def get_version(
        api_version: Optional[str] = Header(None),
        default_version: str = "v2"
    ) -> str:
        """
        Extrai versão da API do header.

        Args:
            api_version: Header API-Version (ex: "v2")
            default_version: Versão padrão se não especificado

        Returns:
            Versão da API
        """
        version = api_version or default_version

        if version not in APIVersionManager.VERSIONS:
            version = default_version

        return version

    @staticmethod
    def get_version_info(version: str) -> dict:
        """Obtém informações da versão."""
        return APIVersionManager.VERSIONS.get(
            version,
            {"status": "unknown"}
        )

    @staticmethod
    def is_deprecated(version: str) -> bool:
        """Verifica se versão está deprecated."""
        info = APIVersionManager.get_version_info(version)
        return info.get("status") == "deprecated"

    @staticmethod
    def is_sunset(version: str) -> bool:
        """Verifica se versão atingiu sunset (descontinuada)."""
        info = APIVersionManager.get_version_info(version)
        sunset_at = info.get("sunset_at")

        if not sunset_at:
            return False

        return datetime.now() > sunset_at

    @staticmethod
    def get_endpoints(version: str) -> list:
        """Obtém endpoints disponíveis para versão."""
        return APIVersionManager.ENDPOINTS.get(version, [])


def version_deprecated(version: str):
    """
    Decorator para marcar endpoint como deprecated.

    Args:
        version: Versão que está deprecated
    """
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def wrapper(*args, response: Response = None, **kwargs) -> Any:
            info = APIVersionManager.get_version_info(version)

            # Headers de deprecação
            if response:
                response.headers["Deprecation"] = "true"
                response.headers["Sunset"] = info.get("sunset_at", "").isoformat() if info.get("sunset_at") else ""

                if info.get("replacement"):
                    response.headers["Link"] = f'</api/{info["replacement"]}{kwargs.get("path", "")}>; rel="successor-version"'

                response.headers["X-API-Warn"] = info.get("message", "")

            logger_app.warning(
                f"API v{version} endpoint chamado",
                extra={
                    "version": version,
                    "replacement": info.get("replacement"),
                    "sunset_at": info.get("sunset_at")
                }
            )

            return await func(*args, **kwargs)

        return wrapper

    return decorator


def version_route(
    router: APIRouter,
    version: str,
    path: str,
    methods: list,
    endpoint: Callable,
    deprecated: bool = False
):
    """
    Registra rota com suporte a versionamento.

    Args:
        router: FastAPI router
        version: Versão da API (v1, v2, etc)
        path: Caminho do endpoint
        methods: Métodos HTTP
        endpoint: Função do endpoint
        deprecated: Se está deprecated
    """
    full_path = f"/api/{version}{path}"

    # Aplica decorator se deprecated
    if deprecated:
        endpoint = version_deprecated(version)(endpoint)

    # Registra rota
    if "get" in [m.lower() for m in methods]:
        router.get(full_path)(endpoint)
    if "post" in [m.lower() for m in methods]:
        router.post(full_path)(endpoint)
    if "put" in [m.lower() for m in methods]:
        router.put(full_path)(endpoint)
    if "delete" in [m.lower() for m in methods]:
        router.delete(full_path)(endpoint)

    logger_app.info(
        f"API endpoint registrado",
        extra={
            "version": version,
            "path": full_path,
            "deprecated": deprecated
        }
    )


class VersionedEndpoints:
    """Gerenciador de endpoints versionados."""

    def __init__(self):
        self.routes = {}

    def register(
        self,
        path: str,
        version: str,
        methods: list,
        endpoint: Callable,
        deprecated: bool = False
    ):
        """Registra endpoint versionado."""
        key = f"{version}:{path}"

        self.routes[key] = {
            "path": path,
            "version": version,
            "methods": methods,
            "endpoint": endpoint,
            "deprecated": deprecated
        }

    def get(self, path: str, version: str = "v2"):
        """Obtém endpoint para versão."""
        key = f"{version}:{path}"

        if key not in self.routes:
            # Fallback para v1 se v2 não existir
            if version == "v2":
                key = f"v1:{path}"

        return self.routes.get(key)

    def list_endpoints(self, version: str = None) -> list:
        """Lista todos os endpoints."""
        endpoints = []

        for key, route in self.routes.items():
            if version is None or route["version"] == version:
                endpoints.append({
                    "path": route["path"],
                    "version": route["version"],
                    "methods": route["methods"],
                    "deprecated": route["deprecated"]
                })

        return endpoints


# ============================================================================
# MIDDLEWARE DE VERSIONAMENTO
# ============================================================================

class VersionHeaderMiddleware:
    """Middleware para adicionar headers de versionamento."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                # Adiciona header de versão
                headers = list(message.get("headers", []))
                headers.append((b"x-api-version", b"v2"))
                headers.append((b"x-api-deprecation-info", b"Use API v2 for latest features"))

                message["headers"] = headers

            await send(message)

        await self.app(scope, receive, send_wrapper)


# ============================================================================
# UTILS
# ============================================================================

def get_latest_version() -> str:
    """Obtém versão mais recente."""
    versions = list(APIVersionManager.VERSIONS.keys())
    return sorted(versions)[-1]


def migrate_endpoint(v1_response: dict, to_version: str = "v2") -> dict:
    """
    Migra resposta de v1 para v2.

    Args:
        v1_response: Resposta em formato v1
        to_version: Versão destino

    Returns:
        Resposta migrada
    """
    if to_version == "v2":
        # Exemplo: v1 usa 'id', v2 usa 'uuid'
        response = v1_response.copy()

        # Transformações
        if "id" in response:
            response["uuid"] = str(response["id"])

        # Adiciona metadados v2
        response["_meta"] = {
            "api_version": "v2",
            "timestamp": datetime.now().isoformat()
        }

        return response

    return v1_response


if __name__ == "__main__":
    print("\n" + "="*70)
    print("API VERSIONAMENTO - TESTE")
    print("="*70)

    # Teste de versões
    for version in ["v1", "v2"]:
        info = APIVersionManager.get_version_info(version)
        print(f"\nVersão {version}:")
        print(f"  Status: {info.get('status')}")
        print(f"  Deprecated: {APIVersionManager.is_deprecated(version)}")
        print(f"  Endpoints: {APIVersionManager.get_endpoints(version)}")

    print("\n✓ API Versionamento configurado")
    print("="*70 + "\n")
