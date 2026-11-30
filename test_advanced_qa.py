"""
Testes Avançados & QA - E2E, Load Testing, Security Testing, Coverage
Production-Ready Testing Suite v4.0

Componentes:
- Testes E2E com pytest
- Testes de carga/stress
- Testes de segurança
- Coverage tracking
- CI/CD ready
- Mutation testing patterns
"""

import pytest
import time
import asyncio
import threading
import json
from typing import List, Dict, Any, Callable
from pathlib import Path
from datetime import datetime
import logging

# Dependências
from performance_optimization import CacheManager, CompressionManager, MemoryProfiler
from security_advanced import (
    EncryptionManager, TwoFactorAuthManager, RBACManager,
    JWTTokenManager, AuditLogManager, Role, AuditAction
)

logger = logging.getLogger(__name__)


# ============================================================================
# TEST FIXTURES
# ============================================================================

@pytest.fixture
def encryption_manager():
    """Fixture de EncryptionManager."""
    return EncryptionManager()


@pytest.fixture
def tfa_manager():
    """Fixture de TwoFactorAuthManager."""
    return TwoFactorAuthManager()


@pytest.fixture
def jwt_manager():
    """Fixture de JWTTokenManager."""
    return JWTTokenManager("test-secret-key")


@pytest.fixture
def audit_logger():
    """Fixture de AuditLogManager."""
    return AuditLogManager()


@pytest.fixture
def cache_manager():
    """Fixture de CacheManager."""
    cache = CacheManager()
    yield cache
    cache.clear()


# ============================================================================
# SECURITY TESTS
# ============================================================================

class TestEncryption:
    """Testes de encriptação."""

    def test_encrypt_decrypt_roundtrip(self, encryption_manager):
        """Testa ciclo de encriptação."""
        plaintext = "Dados sensíveis para testar"

        encrypted = encryption_manager.encrypt(plaintext)
        decrypted = encryption_manager.decrypt(encrypted)

        assert decrypted == plaintext
        assert encrypted != plaintext

    def test_different_encryptions_different_ciphertexts(self, encryption_manager):
        """Testa que mesma senha produz diferentes ciphertexts."""
        plaintext = "Teste"

        # Nota: Fernet usa IV aleatório, então outputs devem ser diferentes
        encrypted1 = encryption_manager.encrypt(plaintext)
        encrypted2 = encryption_manager.encrypt(plaintext)

        assert encrypted1 != encrypted2

    def test_password_hashing(self, encryption_manager):
        """Testa hash de senha."""
        password = "minha_senha_super_segura_123"

        hash1 = encryption_manager.hash_password(password)
        hash2 = encryption_manager.hash_password(password)

        # Hashes devem ser diferentes (salts diferentes)
        assert hash1 != hash2

        # Mas ambos devem verificar como corretos
        assert encryption_manager.verify_password(password, hash1)
        assert encryption_manager.verify_password(password, hash2)

    def test_password_verification_fails_wrong_password(self, encryption_manager):
        """Testa que senha errada falha."""
        password = "senha_correta"
        wrong_password = "senha_errada"

        hashed = encryption_manager.hash_password(password)

        assert not encryption_manager.verify_password(wrong_password, hashed)


class TestTwoFactorAuth:
    """Testes de 2FA."""

    def test_generate_secret(self, tfa_manager):
        """Testa geração de secret."""
        secret = tfa_manager.generate_secret()

        assert secret is not None
        assert len(secret) > 0

    def test_provisioning_uri(self, tfa_manager):
        """Testa URI de provisionamento."""
        secret = tfa_manager.generate_secret()
        uri = tfa_manager.get_totp_provisioning_uri("user@example.com", secret)

        assert "otpauth://totp/" in uri
        assert "user@example.com" in uri

    def test_token_verification(self, tfa_manager):
        """Testa verificação de token."""
        secret = tfa_manager.generate_secret()

        # Gerar token válido
        import pyotp
        totp = pyotp.TOTP(secret)
        valid_token = totp.now()

        # Verificar token
        assert tfa_manager.verify_token(secret, valid_token)

    def test_invalid_token_fails(self, tfa_manager):
        """Testa que token inválido falha."""
        secret = tfa_manager.generate_secret()

        assert not tfa_manager.verify_token(secret, "000000")


class TestRBAC:
    """Testes de RBAC."""

    def test_admin_has_all_permissions(self):
        """Testa que admin tem todas as permissões."""
        admin_perms = RBACManager.get_permissions(Role.ADMIN)

        assert len(admin_perms) > 0
        assert "delete_model" in admin_perms
        assert "manage_users" in admin_perms

    def test_editor_has_no_delete_permission(self):
        """Testa que editor não pode deletar."""
        can_delete = RBACManager.can_perform_action(Role.EDITOR, "delete", "model")

        assert not can_delete

    def test_viewer_read_only(self):
        """Testa que viewer é read-only."""
        viewer_perms = RBACManager.get_permissions(Role.VIEWER)

        for perm in viewer_perms:
            assert "read" in perm or "view" in perm

    def test_guest_very_limited(self):
        """Testa que guest tem permissões limitadas."""
        guest_perms = RBACManager.get_permissions(Role.GUEST)

        assert len(guest_perms) < 5


class TestJWT:
    """Testes de JWT."""

    def test_token_generation(self, jwt_manager):
        """Testa geração de token."""
        token = jwt_manager.generate_token("user123", Role.EDITOR)

        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 0

    def test_token_verification(self, jwt_manager):
        """Testa verificação de token."""
        user_id = "user123"
        token = jwt_manager.generate_token(user_id, Role.ADMIN)

        payload = jwt_manager.verify_token(token)

        assert payload is not None
        assert payload["user_id"] == user_id
        assert payload["role"] == Role.ADMIN.value

    def test_expired_token_fails(self, jwt_manager):
        """Testa que token expirado falha."""
        # Usar gerenciador com expiração imediata
        import jwt as pyjwt
        expired_token = pyjwt.encode(
            {
                "user_id": "user123",
                "role": Role.EDITOR.value,
                "exp": time.time() - 3600  # 1 hora atrás
            },
            "test-secret-key",
            algorithm="HS256"
        )

        payload = jwt_manager.verify_token(expired_token)
        assert payload is None

    def test_token_refresh(self, jwt_manager):
        """Testa refresh de token."""
        original_token = jwt_manager.generate_token("user123", Role.EDITOR)
        new_token = jwt_manager.refresh_token(original_token)

        assert new_token is not None
        assert new_token != original_token


class TestAuditLog:
    """Testes de audit log."""

    def test_log_action(self, audit_logger):
        """Testa logging de ação."""
        log_id = audit_logger.log_action(
            user_id="user123",
            action=AuditAction.CREATE,
            resource="model",
            ip_address="192.168.1.100",
            user_agent="Mozilla/5.0..."
        )

        assert log_id is not None
        assert len(log_id) > 0

    def test_get_logs_filtered(self, audit_logger):
        """Testa filtro de logs."""
        # Registrar múltiplas ações
        audit_logger.log_action(
            user_id="user1",
            action=AuditAction.LOGIN,
            resource="auth",
            ip_address="192.168.1.1",
            user_agent="Chrome"
        )

        audit_logger.log_action(
            user_id="user2",
            action=AuditAction.CREATE,
            resource="model",
            ip_address="192.168.1.2",
            user_agent="Firefox"
        )

        # Filtrar
        user1_logs = audit_logger.get_logs(user_id="user1")

        assert len(user1_logs) > 0
        assert all(log.user_id == "user1" for log in user1_logs)


# ============================================================================
# PERFORMANCE TESTS
# ============================================================================

class TestCaching:
    """Testes de cache."""

    def test_cache_hit(self, cache_manager):
        """Testa cache hit."""
        key = "test_key"
        value = {"data": "test"}

        cache_manager.set(key, value)
        cached = cache_manager.get(key)

        assert cached == value

    def test_cache_miss(self, cache_manager):
        """Testa cache miss."""
        result = cache_manager.get("non_existent_key")

        assert result is None

    def test_cache_ttl_expiration(self, cache_manager):
        """Testa expiração de TTL."""
        cache_manager.set("temp_key", "temp_value", ttl=1)

        # Verificar que existe
        assert cache_manager.get("temp_key") == "temp_value"

        # Esperar expiração
        time.sleep(1.1)

        # Verificar que expirou
        assert cache_manager.get("temp_key") is None

    def test_cache_delete(self, cache_manager):
        """Testa deleção de cache."""
        cache_manager.set("del_key", "del_value")
        cache_manager.delete("del_key")

        assert cache_manager.get("del_key") is None


class TestCompression:
    """Testes de compressão."""

    def test_gzip_roundtrip(self):
        """Testa ciclo gzip."""
        original = b"Dados de teste para compressão" * 100

        compressed = CompressionManager.compress_gzip(original)
        decompressed = CompressionManager.decompress_gzip(compressed)

        assert decompressed == original

    def test_brotli_roundtrip(self):
        """Testa ciclo brotli."""
        original = b"Dados de teste para compressão" * 100

        compressed = CompressionManager.compress_brotli(original)
        decompressed = CompressionManager.decompress_brotli(compressed)

        assert decompressed == original

    def test_compression_ratio(self):
        """Testa ratio de compressão."""
        original = b"AAAA" * 1000

        compressed = CompressionManager.compress_gzip(original)
        ratio = CompressionManager.get_compression_ratio(len(original), len(compressed))

        # Dados repetidos devem comprimir bastante
        assert ratio > 90


# ============================================================================
# LOAD TESTS
# ============================================================================

class TestLoadPerformance:
    """Testes de carga."""

    def test_concurrent_cache_access(self, cache_manager):
        """Testa acesso concorrente ao cache."""
        results = []

        def access_cache(key: str, value: Any):
            cache_manager.set(key, value)
            retrieved = cache_manager.get(key)
            results.append(retrieved == value)

        threads = []
        for i in range(10):
            t = threading.Thread(
                target=access_cache,
                args=(f"key_{i}", f"value_{i}")
            )
            threads.append(t)
            t.start()

        for t in threads:
            t.join()

        assert all(results)

    def test_encryption_performance(self, encryption_manager):
        """Testa performance de encriptação."""
        data = "Dados para encriptar" * 100

        start = time.time()
        for _ in range(100):
            encrypted = encryption_manager.encrypt(data)
            encryption_manager.decrypt(encrypted)
        elapsed = time.time() - start

        # Deve ser rápido (< 1 segundo para 100 iterações)
        assert elapsed < 1.0

        logger.info(f"Encriptação: 100 ciclos em {elapsed:.3f}s")

    def test_many_audit_logs(self, audit_logger):
        """Testa criação de muitos audit logs."""
        start = time.time()

        for i in range(1000):
            audit_logger.log_action(
                user_id=f"user_{i % 10}",
                action=AuditAction.UPDATE,
                resource="model",
                ip_address="192.168.1.1",
                user_agent="Test"
            )

        elapsed = time.time() - start

        # Deve ser eficiente
        assert elapsed < 5.0
        assert len(audit_logger.logs) == 1000


# ============================================================================
# INTEGRATION TESTS
# ============================================================================

class TestIntegration:
    """Testes de integração."""

    def test_user_authentication_flow(self, encryption_manager, jwt_manager, audit_logger):
        """Testa fluxo completo de autenticação."""
        username = "testuser"
        password = "test_password_123"

        # Registrar usuário (hash de senha)
        hashed_pwd = encryption_manager.hash_password(password)

        # Login
        if encryption_manager.verify_password(password, hashed_pwd):
            token = jwt_manager.generate_token(username, Role.EDITOR)
            audit_logger.log_action(
                user_id=username,
                action=AuditAction.LOGIN,
                resource="authentication",
                ip_address="192.168.1.100",
                user_agent="TestAgent"
            )

        # Verificar token
        payload = jwt_manager.verify_token(token)

        assert payload is not None
        assert payload["user_id"] == username

        # Verificar audit log
        logs = audit_logger.get_logs(user_id=username, action=AuditAction.LOGIN)
        assert len(logs) > 0

    def test_secure_data_handling(self, encryption_manager, cache_manager):
        """Testa manipulação segura de dados."""
        sensitive_data = {
            "api_key": "sk_live_123456789",
            "token": "auth_token_xyz"
        }

        # Encriptar dados sensíveis
        encrypted = encryption_manager.encrypt(json.dumps(sensitive_data))

        # Armazenar em cache (já encriptado)
        cache_manager.set("sensitive_data", encrypted)

        # Recuperar e descriptografar
        retrieved_encrypted = cache_manager.get("sensitive_data")
        decrypted = json.loads(encryption_manager.decrypt(retrieved_encrypted))

        assert decrypted == sensitive_data


# ============================================================================
# PYTEST CONFIGURATION
# ============================================================================

def pytest_configure(config):
    """Configuração de pytest."""
    config.addinivalue_line(
        "markers", "slow: marca test como lento"
    )
    config.addinivalue_line(
        "markers", "security: marca test como teste de segurança"
    )


# ============================================================================
# COVERAGE CONFIG
# ============================================================================

"""
Para executar testes com coverage:

    pytest --cov=. --cov-report=html --cov-report=term-missing

Para executar apenas testes de segurança:

    pytest -m security

Para executar com output verboso:

    pytest -v --tb=short
"""

if __name__ == "__main__":
    # Executar testes
    pytest.main([
        __file__,
        "-v",
        "--tb=short",
        "--cov=security_advanced",
        "--cov=performance_optimization",
        "--cov-report=term-missing"
    ])
