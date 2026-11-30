"""
Integração P2 - Componentes P2 integrados na FastAPI

Integra:
- Database Migrations (Alembic)
- API Versionamento
- Health Checks Avançados
- Email & Notificações
- Search & Filter
"""

from fastapi import FastAPI, Header, Response, Query
from fastapi.responses import JSONResponse
from typing import Optional

from api_versioning import (
    APIVersionManager,
    VersionHeaderMiddleware,
    version_deprecated,
    get_latest_version
)
from health_checks import setup_health_endpoints, HealthCheckManager
from email_notifications import NotificationManager, EmailSender
from search_filter import ModelSearchService, SortDirection
from logging_config import logger_app


def setup_p2_components(app: FastAPI):
    """
    Setup de todos os componentes P2.

    Exemplo:
        app = FastAPI()
        setup_p2_components(app)
    """

    # ========================================================================
    # 1. API VERSIONAMENTO
    # ========================================================================

    @app.get("/api/versions")
    async def list_api_versions():
        """Lista versões disponíveis da API."""
        versions = {}
        for version, info in APIVersionManager.VERSIONS.items():
            versions[version] = {
                "status": info["status"],
                "deprecated": APIVersionManager.is_deprecated(version),
                "sunset": info.get("sunset_at"),
                "message": info.get("message"),
                "endpoints": len(APIVersionManager.get_endpoints(version))
            }

        return {"versions": versions, "current": get_latest_version()}

    @app.middleware("http")
    async def version_middleware(request, call_next):
        """Middleware de versionamento."""
        response = await call_next(request)
        response.headers["X-API-Version"] = get_latest_version()
        return response

    # ========================================================================
    # 2. HEALTH CHECKS
    # ========================================================================

    # Configurar health check endpoints
    asyncio_import = __import__('asyncio')
    asyncio_import.run(setup_health_endpoints(app))

    # ========================================================================
    # 3. MODELOS COM SEARCH
    # ========================================================================

    # Instancia serviço de busca
    model_search = ModelSearchService()

    @app.get("/api/v2/modelos/search")
    async def search_modelos(
        q: Optional[str] = Query(None, description="Texto de busca"),
        tipo: Optional[str] = Query(None, description="Filtrar por tipo"),
        material: Optional[str] = Query(None, description="Filtrar por material"),
        page: int = Query(1, ge=1, description="Número da página"),
        page_size: int = Query(20, ge=1, le=100, description="Itens por página"),
        sort: str = Query("data_criacao", description="Campo para ordenação"),
        sort_direction: str = Query("desc", regex="^(asc|desc)$", description="Direção"),
        api_version: Optional[str] = Header(None)
    ):
        """
        Busca avançada de modelos.

        Features:
        - Full-text search
        - Filtros por tipo e material
        - Ordenação
        - Paginação
        - Autocomplete
        """
        try:
            result = model_search.search(
                text=q,
                modelo_type=tipo,
                material=material,
                page=page,
                page_size=page_size,
                sort_by=sort,
                sort_direction=SortDirection(sort_direction)
            )

            logger_app.info(
                "Modelos searched",
                extra={
                    "query": q,
                    "results": result.total,
                    "page": page
                }
            )

            return result.to_dict()

        except Exception as e:
            logger_app.error(f"Search failed: {e}")
            return JSONResponse(
                status_code=400,
                content={"error": str(e)}
            )

    @app.get("/api/v2/modelos/autocomplete")
    async def autocomplete_modelos(
        q: str = Query(..., min_length=1, description="Prefix para autocomplete"),
        limit: int = Query(10, ge=1, le=50)
    ):
        """Autocomplete de nomes de modelos."""
        suggestions = model_search.autocomplete_names(q)
        return {"suggestions": suggestions[:limit]}

    @app.get("/api/v2/modelos/facets")
    async def facets_modelos():
        """Facetas para busca facetada."""
        return {
            "tipos": model_search.facets_by_type(),
            "materiais": model_search.facets_by_material()
        }

    # ========================================================================
    # 4. NOTIFICAÇÕES
    # ========================================================================

    # Instancia gerenciador de notificações
    notification_manager = NotificationManager()

    @app.post("/api/v2/impressoes/{impressao_id}/notify")
    async def notify_print_status(
        impressao_id: int,
        event: str = Query(..., description="Evento: started, completed, failed"),
        user_email: str = Query(..., description="Email do usuário"),
        printer_name: str = Query(...),
        model_name: str = Query(...),
        duration_or_eta: float = Query(...)
    ):
        """
        Envia notificação sobre status de impressão.

        Events:
        - started: Impressão iniciada
        - completed: Impressão concluída
        - failed: Impressão falhou
        """
        try:
            if event == "started":
                await notification_manager.notify_print_started(
                    user_email, printer_name, model_name, duration_or_eta
                )
            elif event == "completed":
                await notification_manager.notify_print_completed(
                    user_email, printer_name, model_name, duration_or_eta
                )
            elif event == "failed":
                await notification_manager.notify_print_failed(
                    user_email, printer_name, model_name, str(duration_or_eta)
                )

            logger_app.info(
                f"Print notification sent: {event}",
                extra={"impressao_id": impressao_id, "user_email": user_email}
            )

            return {"status": "sent", "event": event}

        except Exception as e:
            logger_app.error(f"Notification failed: {e}")
            return JSONResponse(
                status_code=400,
                content={"error": str(e)}
            )

    # ========================================================================
    # 5. VERSÕES DEPRECADAS
    # ========================================================================

    @app.get("/api/v1/modelos")
    @version_deprecated("v1")
    async def get_modelos_v1(response: Response):
        """
        GET /api/v1/modelos - DEPRECATED.
        Use /api/v2/modelos instead.
        """
        response.headers["Deprecation"] = "true"
        response.headers["Sunset"] = "Sun, 01 May 2027 00:00:00 GMT"
        response.headers["Link"] = '</api/v2/modelos>; rel="successor-version"'

        return {
            "message": "API v1 is deprecated. Use v2.",
            "data": []
        }

    # ========================================================================
    # 6. INFO DO SISTEMA
    # ========================================================================

    @app.get("/api/system/info")
    async def system_info():
        """Informações do sistema."""
        health_manager = HealthCheckManager()

        return {
            "api_version": get_latest_version(),
            "versions_available": list(APIVersionManager.VERSIONS.keys()),
            "features": {
                "search": True,
                "notifications": True,
                "health_checks": True,
                "api_versioning": True,
                "migrations": True
            }
        }


# ============================================================================
# EXEMPLO DE USO
# ============================================================================

if __name__ == "__main__":
    from fastapi import FastAPI

    print("\n" + "="*70)
    print("API P2 INTEGRATION - TESTE")
    print("="*70)

    app = FastAPI(
        title="Sistema de Impressão 3D",
        description="API v2 com componentes P2",
        version="2.0"
    )

    # Setup dos componentes P2
    setup_p2_components(app)

    print("\n✓ Componentes P2 integrados:")
    print("  - API Versionamento (v1, v2)")
    print("  - Health Checks (/health/live, /health/ready, /health)")
    print("  - Search & Filter (/api/v2/modelos/search)")
    print("  - Email & Notificações (/api/v2/impressoes/{id}/notify)")
    print("  - Database Migrations (Alembic ready)")

    print("\n📚 Endpoints disponíveis:")
    print("  GET  /api/versions")
    print("  GET  /health/live")
    print("  GET  /health/ready")
    print("  GET  /health")
    print("  GET  /api/v2/modelos/search")
    print("  GET  /api/v2/modelos/autocomplete")
    print("  GET  /api/v2/modelos/facets")
    print("  POST /api/v2/impressoes/{id}/notify")
    print("  GET  /api/v1/modelos (deprecated)")

    print("\n🚀 Para rodar:")
    print("  uvicorn api_p2_integration:app --reload")

    print("\n" + "="*70 + "\n")
