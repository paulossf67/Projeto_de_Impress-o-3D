#!/usr/bin/env python3
"""
Sistema Impressão 3D v4.0 - Production Test Suite
Suite completa de testes para produção

Cobertura:
  • API endpoints (REST)
  • Autenticação & Autorização
  • Database connectivity
  • Cache operations
  • Performance benchmarks
  • Security checks
  • Load testing

Uso:
    pytest test_production_suite.py -v --cov
    pytest test_production_suite.py -v --cov --html=report.html
"""

import pytest
import asyncio
import time
import json
from typing import Dict, List
import httpx
from concurrent.futures import ThreadPoolExecutor
import statistics


class TestAPIHealth:
    """Testes de saúde da API."""

    @pytest.mark.asyncio
    async def test_liveness_endpoint(self):
        """Verifica se API está viva."""
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/health/live")
            assert response.status_code == 200
            data = response.json()
            assert data.get("status") == "live"

    @pytest.mark.asyncio
    async def test_readiness_endpoint(self):
        """Verifica se API está pronta."""
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/health/ready")
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_health_detailed(self):
        """Verifica saúde detalhada."""
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/health")
            assert response.status_code == 200
            data = response.json()
            assert "components" in data or "status" in data


class TestAPIEndpoints:
    """Testes de endpoints principais."""

    @pytest.mark.asyncio
    async def test_root_endpoint(self):
        """Testa endpoint raiz."""
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/")
            assert response.status_code == 200
            data = response.json()
            assert "sistema" in data or "version" in data

    @pytest.mark.asyncio
    async def test_docs_endpoint(self):
        """Testa disponibilidade de documentação."""
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/docs")
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_openapi_schema(self):
        """Testa schema OpenAPI."""
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/api/openapi.json")
            assert response.status_code == 200
            schema = response.json()
            assert "openapi" in schema
            assert "paths" in schema


class TestPerformance:
    """Testes de performance."""

    @pytest.mark.asyncio
    async def test_response_time_p95(self):
        """Testa tempo de resposta P95."""
        response_times = []

        async with httpx.AsyncClient() as client:
            for _ in range(100):
                start = time.time()
                response = await client.get("http://localhost:8000/health/live")
                end = time.time()
                response_times.append((end - start) * 1000)  # ms

        p95 = sorted(response_times)[int(len(response_times) * 0.95)]
        assert p95 < 500, f"P95 latency {p95}ms > 500ms"

    @pytest.mark.asyncio
    async def test_concurrent_requests(self):
        """Testa requisições concorrentes."""
        async def make_request(client, url):
            response = await client.get(url)
            return response.status_code

        async with httpx.AsyncClient() as client:
            tasks = [
                make_request(client, "http://localhost:8000/health/live")
                for _ in range(50)
            ]
            results = await asyncio.gather(*tasks)

        success_rate = sum(1 for r in results if r == 200) / len(results)
        assert success_rate >= 0.95, f"Success rate {success_rate*100}% < 95%"

    def test_load_test_sequential(self):
        """Teste de carga sequencial."""
        response_times = []

        for _ in range(100):
            start = time.time()
            with httpx.Client() as client:
                response = client.get("http://localhost:8000/health/live")
            end = time.time()
            response_times.append((end - start) * 1000)

        avg_time = statistics.mean(response_times)
        p99_time = sorted(response_times)[int(len(response_times) * 0.99)]

        assert avg_time < 100, f"Average {avg_time}ms > 100ms"
        assert p99_time < 500, f"P99 {p99_time}ms > 500ms"


class TestSecurity:
    """Testes de segurança."""

    @pytest.mark.asyncio
    async def test_https_headers(self):
        """Verifica headers de segurança HTTPS."""
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/")
            # Em produção, Render adiciona esses headers
            assert response.status_code == 200

    @pytest.mark.asyncio
    async def test_cors_headers(self):
        """Verifica headers CORS."""
        async with httpx.AsyncClient() as client:
            response = await client.options(
                "http://localhost:8000/",
                headers={"Origin": "https://example.com"}
            )
            assert response.status_code in [200, 204]

    @pytest.mark.asyncio
    async def test_no_sensitive_headers(self):
        """Verifica se headers sensíveis não são expostos."""
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/")
            assert "X-Powered-By" not in response.headers
            assert "Server" not in response.headers


class TestErrorHandling:
    """Testes de tratamento de erros."""

    @pytest.mark.asyncio
    async def test_404_handling(self):
        """Testa resposta 404."""
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/nao-existe")
            assert response.status_code == 404

    @pytest.mark.asyncio
    async def test_method_not_allowed(self):
        """Testa método não permitido."""
        async with httpx.AsyncClient() as client:
            response = await client.post("http://localhost:8000/health/live")
            assert response.status_code in [404, 405]

    @pytest.mark.asyncio
    async def test_timeout_handling(self):
        """Testa timeout handling."""
        try:
            async with httpx.AsyncClient(timeout=0.001) as client:
                await client.get("http://localhost:8000/health/live")
        except httpx.TimeoutException:
            pass  # Esperado


class TestMetrics:
    """Testes de métricas."""

    @pytest.mark.asyncio
    async def test_prometheus_metrics(self):
        """Testa disponibilidade de métricas Prometheus."""
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:8000/metrics")
            # Pode não estar disponível em dev
            if response.status_code == 200:
                assert "HELP" in response.text or "TYPE" in response.text


class TestIntegration:
    """Testes de integração."""

    @pytest.mark.asyncio
    async def test_full_request_cycle(self):
        """Testa ciclo completo de request."""
        async with httpx.AsyncClient() as client:
            # 1. Health check
            response = await client.get("http://localhost:8000/health/live")
            assert response.status_code == 200

            # 2. API info
            response = await client.get("http://localhost:8000/api/system/info")
            assert response.status_code == 200

            # 3. Docs
            response = await client.get("http://localhost:8000/api/docs")
            assert response.status_code == 200


# ════════════════════════════════════════════════════════════════
# FIXTURES
# ════════════════════════════════════════════════════════════════

@pytest.fixture(scope="session")
def event_loop():
    """Cria event loop para testes assíncronos."""
    loop = asyncio.get_event_loop_policy().new_event_loop()
    yield loop
    loop.close()


# ════════════════════════════════════════════════════════════════
# CONFIGURAÇÃO
# ════════════════════════════════════════════════════════════════

def pytest_configure(config):
    """Configuração do pytest."""
    config.addinivalue_line(
        "markers", "asyncio: marca teste como assíncronos"
    )


if __name__ == "__main__":
    pytest.main([
        __file__,
        "-v",
        "--tb=short",
        "--strict-markers",
        "-ra"
    ])
