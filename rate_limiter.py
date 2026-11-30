"""
Rate Limiter - Proteção contra DDoS e Abuso

Implementa rate limiting com Redis e fallback em memória.
"""

import time
from typing import Optional, Dict
from collections import defaultdict
from datetime import datetime, timedelta


class InMemoryRateLimiter:
    """Rate limiter em memória (fallback)."""

    def __init__(self):
        """Inicializa limiter."""
        self.requests: Dict[str, list] = defaultdict(list)

    def is_allowed(self, key: str, limit: int, window: int) -> bool:
        """
        Verifica se requisição é permitida.

        Args:
            key: Identificador (IP, user_id, etc)
            limit: Número máximo de requisições
            window: Janela de tempo em segundos

        Returns:
            True se permitido
        """
        now = time.time()
        window_start = now - window

        # Limpar requisições antigas
        self.requests[key] = [
            req_time for req_time in self.requests[key]
            if req_time > window_start
        ]

        # Verificar limite
        if len(self.requests[key]) < limit:
            self.requests[key].append(now)
            return True

        return False

    def get_remaining(self, key: str, limit: int, window: int) -> int:
        """Obtém requisições restantes."""
        now = time.time()
        window_start = now - window

        requests = [
            req_time for req_time in self.requests[key]
            if req_time > window_start
        ]

        return max(0, limit - len(requests))


class RedisRateLimiter:
    """Rate limiter usando Redis."""

    def __init__(self, redis_client=None):
        """
        Args:
            redis_client: Cliente Redis (opcional)
        """
        self.redis = redis_client
        self.fallback = InMemoryRateLimiter()

    def is_allowed(self, key: str, limit: int, window: int) -> bool:
        """Verifica se requisição é permitida."""
        if not self.redis:
            return self.fallback.is_allowed(key, limit, window)

        try:
            pipe = self.redis.pipeline()
            now = time.time()

            # Chave com timestamp
            redis_key = f"rate_limit:{key}"

            # Remover requisições antigas
            pipe.zremrangebyscore(redis_key, 0, now - window)

            # Contar requisições na janela
            pipe.zcard(redis_key)

            # Adicionar nova requisição
            pipe.zadd(redis_key, {str(now): now})

            # Expirar chave
            pipe.expire(redis_key, window)

            results = pipe.execute()
            count = results[1]

            return count < limit
        except Exception as e:
            print(f"Erro no Redis, usando fallback: {e}")
            return self.fallback.is_allowed(key, limit, window)

    def get_remaining(self, key: str, limit: int, window: int) -> int:
        """Obtém requisições restantes."""
        if not self.redis:
            return self.fallback.get_remaining(key, limit, window)

        try:
            redis_key = f"rate_limit:{key}"
            now = time.time()

            count = self.redis.zcount(
                redis_key,
                now - window,
                now
            )

            return max(0, limit - count)
        except Exception:
            return self.fallback.get_remaining(key, limit, window)


class RateLimitMiddleware:
    """Middleware para FastAPI."""

    def __init__(self, app, limiter: Optional[RedisRateLimiter] = None,
                 limit: int = 100, window: int = 60):
        """
        Args:
            app: Aplicação FastAPI
            limiter: Instância do limiter
            limit: Requests por window
            window: Janela em segundos
        """
        self.app = app
        self.limiter = limiter or RedisRateLimiter()
        self.limit = limit
        self.window = window

    async def __call__(self, scope, receive, send):
        """ASGI middleware."""
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        # Obter identificador (IP ou user_id)
        client_host = scope.get("client", ["unknown"])[0]
        key = f"ip:{client_host}"

        # Verificar limite
        if not self.limiter.is_allowed(key, self.limit, self.window):
            # Enviar resposta 429 Too Many Requests
            await send({
                "type": "http.response.start",
                "status": 429,
                "headers": [[b"content-type", b"application/json"]],
            })

            await send({
                "type": "http.response.body",
                "body": b'{"detail":"Too many requests"}',
            })
            return

        # Adicionar headers de rate limit
        async def send_wrapper(message):
            if message["type"] == "http.response.start":
                remaining = self.limiter.get_remaining(key, self.limit, self.window)

                headers = list(message.get("headers", []))
                headers.append((b"x-ratelimit-limit", str(self.limit).encode()))
                headers.append((b"x-ratelimit-remaining", str(remaining).encode()))
                headers.append((b"x-ratelimit-reset", str(int(time.time()) + self.window).encode()))

                message["headers"] = headers

            await send(message)

        await self.app(scope, receive, send_wrapper)


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("RATE LIMITER - TESTE")
    print("="*70)

    limiter = InMemoryRateLimiter()

    # Teste com limite de 5 requisições por 10 segundos
    limit = 5
    window = 10

    print(f"\nTeste: {limit} requisições por {window} segundos")
    print("-" * 70)

    for i in range(10):
        allowed = limiter.is_allowed("user:123", limit, window)
        remaining = limiter.get_remaining("user:123", limit, window)

        status = "✓ PERMITIDO" if allowed else "✗ BLOQUEADO"
        print(f"Requisição {i+1}: {status} (Restantes: {remaining})")

        time.sleep(0.5)

    print("\n" + "="*70)
    print("✓ Teste concluído!")
    print("="*70 + "\n")
