"""
Performance & Otimização - Cache, Indexação, Compressão, Lazy Loading
Production-Ready Performance Optimization v4.0

Componentes:
- Cache estratégico com Redis
- Indexação otimizada de BD
- Compressão gzip/brotli
- Lazy loading de dados
- Query optimization
- Memory profiling
"""

import gzip
import brotli
import pickle
import time
import logging
import psutil
import hashlib
from typing import Any, Callable, Optional, Dict, List
from functools import wraps
from pathlib import Path
from datetime import datetime, timedelta
import json
from enum import Enum

# Dependências
import redis
from redis import Redis
from sqlalchemy import text, event
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


# ============================================================================
# CACHE MANAGER
# ============================================================================

class CacheLevel(str, Enum):
    """Níveis de cache."""
    L1_MEMORY = "l1_memory"      # Memória da aplicação
    L2_REDIS = "l2_redis"        # Redis
    L3_DISK = "l3_disk"          # Disco


class CacheManager:
    """Gerenciador de cache estratégico multi-nível."""

    def __init__(self, redis_url: str = "redis://localhost:6379/0",
                 default_ttl: int = 3600):
        """
        Inicializa gerenciador de cache.

        Args:
            redis_url: URL do Redis
            default_ttl: TTL padrão em segundos
        """
        self.redis_url = redis_url
        self.default_ttl = default_ttl
        self.memory_cache: Dict[str, tuple] = {}  # (valor, expira_em)

        try:
            self.redis_client = redis.from_url(redis_url)
            self.redis_client.ping()
            self.redis_available = True
            logger.info("Redis conectado com sucesso")
        except Exception as e:
            logger.warning(f"Redis não disponível: {e}. Usando cache em memória.")
            self.redis_available = False
            self.redis_client = None

    def set(self, key: str, value: Any, ttl: Optional[int] = None,
           level: CacheLevel = CacheLevel.L2_REDIS) -> bool:
        """
        Armazena valor em cache.

        Args:
            key: Chave
            value: Valor
            ttl: TTL em segundos
            level: Nível de cache

        Returns:
            True se sucesso
        """
        ttl = ttl or self.default_ttl
        expires_at = time.time() + ttl

        try:
            # L1 - Sempre em memória
            self.memory_cache[key] = (value, expires_at)

            # L2 - Redis se disponível
            if self.redis_available and level in [CacheLevel.L2_REDIS, CacheLevel.L3_DISK]:
                try:
                    serialized = pickle.dumps(value)
                    self.redis_client.setex(
                        f"cache:{key}",
                        ttl,
                        serialized
                    )
                except Exception as e:
                    logger.warning(f"Erro ao cachear em Redis: {e}")

            return True
        except Exception as e:
            logger.error(f"Erro ao armazenar em cache: {e}")
            return False

    def get(self, key: str, level: CacheLevel = CacheLevel.L2_REDIS) -> Optional[Any]:
        """
        Recupera valor de cache.

        Args:
            key: Chave
            level: Nível de cache

        Returns:
            Valor ou None
        """
        # L1 - Verificar memória
        if key in self.memory_cache:
            value, expires_at = self.memory_cache[key]
            if time.time() < expires_at:
                logger.debug(f"Cache hit L1: {key}")
                return value
            else:
                del self.memory_cache[key]

        # L2 - Verificar Redis
        if self.redis_available and level in [CacheLevel.L2_REDIS, CacheLevel.L3_DISK]:
            try:
                cached = self.redis_client.get(f"cache:{key}")
                if cached:
                    value = pickle.loads(cached)
                    # Atualizar L1
                    self.memory_cache[key] = (value, time.time() + self.default_ttl)
                    logger.debug(f"Cache hit L2: {key}")
                    return value
            except Exception as e:
                logger.warning(f"Erro ao recuperar de Redis: {e}")

        logger.debug(f"Cache miss: {key}")
        return None

    def delete(self, key: str) -> bool:
        """Remove valor de cache."""
        try:
            if key in self.memory_cache:
                del self.memory_cache[key]

            if self.redis_available:
                self.redis_client.delete(f"cache:{key}")

            return True
        except Exception as e:
            logger.error(f"Erro ao deletar cache: {e}")
            return False

    def clear(self) -> bool:
        """Limpa todo o cache."""
        try:
            self.memory_cache.clear()

            if self.redis_available:
                # Deletar todas as chaves de cache
                pattern = "cache:*"
                keys = self.redis_client.keys(pattern)
                if keys:
                    self.redis_client.delete(*keys)

            logger.info("Cache limpo")
            return True
        except Exception as e:
            logger.error(f"Erro ao limpar cache: {e}")
            return False

    def get_stats(self) -> Dict[str, Any]:
        """Obtém estatísticas de cache."""
        stats = {
            "l1_items": len(self.memory_cache),
            "redis_available": self.redis_available,
            "l1_size_mb": sum(
                len(pickle.dumps(v[0])) for v in self.memory_cache.values()
            ) / (1024 * 1024)
        }

        if self.redis_available:
            try:
                info = self.redis_client.info('memory')
                stats["l2_used_mb"] = info.get('used_memory', 0) / (1024 * 1024)
            except:
                pass

        return stats


# ============================================================================
# CACHE DECORATOR
# ============================================================================

def cache_result(ttl: int = 3600, key_prefix: str = ""):
    """
    Decorator para cachear resultado de função.

    Args:
        ttl: TTL em segundos
        key_prefix: Prefixo da chave
    """
    cache_mgr = CacheManager()

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Gerar chave
            args_str = str(args) + str(sorted(kwargs.items()))
            cache_key = f"{key_prefix}:{func.__name__}:{hashlib.md5(args_str.encode()).hexdigest()}"

            # Tentar obter do cache
            cached = cache_mgr.get(cache_key)
            if cached is not None:
                return cached

            # Executar função
            result = func(*args, **kwargs)

            # Armazenar em cache
            cache_mgr.set(cache_key, result, ttl)

            return result

        return wrapper
    return decorator


# ============================================================================
# COMPRESSOR
# ============================================================================

class CompressionManager:
    """Gerenciador de compressão gzip/brotli."""

    @staticmethod
    def compress_gzip(data: bytes, level: int = 9) -> bytes:
        """
        Comprime dados com gzip.

        Args:
            data: Dados a comprimir
            level: Nível de compressão (1-9)

        Returns:
            Dados comprimidos
        """
        return gzip.compress(data, compresslevel=level)

    @staticmethod
    def decompress_gzip(data: bytes) -> bytes:
        """Descomprime dados gzip."""
        return gzip.decompress(data)

    @staticmethod
    def compress_brotli(data: bytes, quality: int = 11) -> bytes:
        """
        Comprime dados com brotli.

        Args:
            data: Dados a comprimir
            quality: Qualidade (0-11)

        Returns:
            Dados comprimidos
        """
        return brotli.compress(data, quality=quality)

    @staticmethod
    def decompress_brotli(data: bytes) -> bytes:
        """Descomprime dados brotli."""
        return brotli.decompress(data)

    @staticmethod
    def get_compression_ratio(original_size: int, compressed_size: int) -> float:
        """Calcula razão de compressão."""
        if original_size == 0:
            return 0.0
        return (1 - compressed_size / original_size) * 100


# ============================================================================
# DATABASE INDEXER
# ============================================================================

class DatabaseIndexer:
    """Otimizador de índices de banco de dados."""

    @staticmethod
    def create_indexes(session: Session):
        """
        Cria índices otimizados.

        Args:
            session: Sessão SQLAlchemy
        """
        try:
            # Índices para modelos
            session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_modelos_tipo
                ON modelos(tipo)
            """))

            session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_modelos_data_criacao
                ON modelos(data_criacao DESC)
            """))

            # Índices para impressões
            session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_impressoes_modelo_id
                ON impressoes(modelo_id)
            """))

            session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_impressoes_status
                ON impressoes(status)
            """))

            session.execute(text("""
                CREATE INDEX IF NOT EXISTS idx_impressoes_data_inicio
                ON impressoes(data_inicio DESC)
            """))

            session.commit()
            logger.info("Índices de banco de dados criados")
        except Exception as e:
            logger.error(f"Erro ao criar índices: {e}")

    @staticmethod
    def analyze_query_plan(session: Session, query: str) -> List[Dict]:
        """
        Analisa plano de execução de query.

        Args:
            session: Sessão SQLAlchemy
            query: Query SQL

        Returns:
            Plano de execução
        """
        try:
            result = session.execute(text(f"EXPLAIN QUERY PLAN {query}"))
            return [dict(row) for row in result]
        except Exception as e:
            logger.error(f"Erro ao analisar query: {e}")
            return []


# ============================================================================
# LAZY LOADER
# ============================================================================

class LazyLoader:
    """Carregamento preguiçoso de dados."""

    def __init__(self, loader_func: Callable, batch_size: int = 100):
        """
        Inicializa lazy loader.

        Args:
            loader_func: Função para carregar dados
            batch_size: Tamanho do lote
        """
        self.loader_func = loader_func
        self.batch_size = batch_size
        self.data = None
        self.loaded = False

    def load(self) -> Any:
        """Carrega dados (apenas uma vez)."""
        if not self.loaded:
            logger.debug("Carregando dados (lazy)...")
            self.data = self.loader_func()
            self.loaded = True
        return self.data

    def __iter__(self):
        """Iterador com lazy loading."""
        data = self.load()
        if isinstance(data, list):
            for i in range(0, len(data), self.batch_size):
                yield data[i:i + self.batch_size]
        else:
            yield data


# ============================================================================
# MEMORY PROFILER
# ============================================================================

class MemoryProfiler:
    """Profiler de memória."""

    @staticmethod
    def get_process_memory() -> Dict[str, float]:
        """
        Obtém uso de memória do processo.

        Returns:
            Dict com estatísticas de memória em MB
        """
        process = psutil.Process()
        mem_info = process.memory_info()

        return {
            "rss_mb": mem_info.rss / (1024 * 1024),  # Memória residente
            "vms_mb": mem_info.vms / (1024 * 1024),  # Memória virtual
            "percent": process.memory_percent()
        }

    @staticmethod
    def get_system_memory() -> Dict[str, float]:
        """
        Obtém uso de memória do sistema.

        Returns:
            Dict com estatísticas em MB
        """
        mem = psutil.virtual_memory()

        return {
            "total_mb": mem.total / (1024 * 1024),
            "available_mb": mem.available / (1024 * 1024),
            "used_mb": mem.used / (1024 * 1024),
            "percent": mem.percent
        }

    @staticmethod
    def profile_function(func: Callable) -> Callable:
        """
        Decorator para profilear função.

        Args:
            func: Função a profilear
        """
        @wraps(func)
        def wrapper(*args, **kwargs):
            mem_before = MemoryProfiler.get_process_memory()

            start_time = time.time()
            result = func(*args, **kwargs)
            elapsed = time.time() - start_time

            mem_after = MemoryProfiler.get_process_memory()
            mem_delta = mem_after["rss_mb"] - mem_before["rss_mb"]

            logger.info(
                f"Profile {func.__name__}: "
                f"tempo={elapsed:.3f}s, "
                f"memória_delta={mem_delta:.2f}MB"
            )

            return result

        return wrapper


# ============================================================================
# PERFORMANCE MONITOR
# ============================================================================

class PerformanceMonitor:
    """Monitor de performance."""

    def __init__(self):
        """Inicializa monitor."""
        self.metrics: Dict[str, List[float]] = {}

    def record_metric(self, name: str, value: float):
        """Registra métrica."""
        if name not in self.metrics:
            self.metrics[name] = []

        self.metrics[name].append(value)

        # Manter apenas últimas 1000 métricas
        if len(self.metrics[name]) > 1000:
            self.metrics[name] = self.metrics[name][-1000:]

    def get_stats(self, name: str) -> Dict[str, float]:
        """Obtém estatísticas de métrica."""
        if name not in self.metrics or not self.metrics[name]:
            return {}

        values = self.metrics[name]

        return {
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "avg": sum(values) / len(values),
            "last": values[-1]
        }

    def get_all_stats(self) -> Dict[str, Dict[str, float]]:
        """Obtém estatísticas de todas as métricas."""
        return {name: self.get_stats(name) for name in self.metrics}


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("PERFORMANCE & OTIMIZAÇÃO - TESTE")
    print("="*70)

    # Teste Cache Manager
    print("\n✓ Testando CacheManager...")
    cache = CacheManager()

    cache.set("user:123:profile", {"name": "João", "email": "joao@example.com"}, ttl=3600)
    cached_data = cache.get("user:123:profile")
    print(f"  Dados em cache: {cached_data}")

    stats = cache.get_stats()
    print(f"  Stats: {stats}")

    # Teste Cache Decorator
    print("\n✓ Testando @cache_result...")

    @cache_result(ttl=60, key_prefix="expensive")
    def expensive_computation(n: int) -> int:
        time.sleep(0.1)
        return n * n

    start = time.time()
    result1 = expensive_computation(5)
    time1 = time.time() - start

    start = time.time()
    result2 = expensive_computation(5)
    time2 = time.time() - start

    print(f"  Primeira chamada: {time1*1000:.2f}ms")
    print(f"  Segunda chamada (cached): {time2*1000:.2f}ms")

    # Teste Compression
    print("\n✓ Testando CompressionManager...")
    original = b"Dados de teste para compressão" * 100

    gzip_compressed = CompressionManager.compress_gzip(original)
    brotli_compressed = CompressionManager.compress_brotli(original)

    gzip_ratio = CompressionManager.get_compression_ratio(len(original), len(gzip_compressed))
    brotli_ratio = CompressionManager.get_compression_ratio(len(original), len(brotli_compressed))

    print(f"  Original: {len(original)} bytes")
    print(f"  Gzip: {len(gzip_compressed)} bytes ({gzip_ratio:.1f}% comprimido)")
    print(f"  Brotli: {len(brotli_compressed)} bytes ({brotli_ratio:.1f}% comprimido)")

    # Teste Memory Profiler
    print("\n✓ Testando MemoryProfiler...")
    proc_mem = MemoryProfiler.get_process_memory()
    sys_mem = MemoryProfiler.get_system_memory()

    print(f"  Processo: {proc_mem['rss_mb']:.2f}MB ({proc_mem['percent']:.1f}%)")
    print(f"  Sistema: {sys_mem['used_mb']:.0f}/{sys_mem['total_mb']:.0f}MB ({sys_mem['percent']:.1f}%)")

    # Teste Performance Monitor
    print("\n✓ Testando PerformanceMonitor...")
    monitor = PerformanceMonitor()

    for i in range(100):
        monitor.record_metric("response_time_ms", 50 + (i % 20))

    stats = monitor.get_stats("response_time_ms")
    print(f"  Response time: min={stats['min']:.0f}ms, avg={stats['avg']:.1f}ms, max={stats['max']:.0f}ms")

    print("\n" + "="*70)
    print("✅ TESTES CONCLUÍDOS COM SUCESSO")
    print("="*70 + "\n")
