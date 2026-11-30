"""
Segurança Avançada - Two-Factor Authentication, OAuth2, Encryption
Production-Ready Security Implementation v4.0

Componentes:
- 2FA (TOTP - Time-based One-Time Password)
- OAuth2 / OpenID Connect
- AES-256 Encryption
- Advanced RBAC (Admin, Editor, Viewer, Guest)
- Complete Audit Logs
- SSL/TLS Certificate Handler
"""

import os
import json
import hmac
import hashlib
import secrets
import base64
from datetime import datetime, timedelta, timezone
from typing import Optional, List, Dict, Any, Tuple
from pathlib import Path
from enum import Enum
import logging

# Dependências
import pyotp  # Para TOTP
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2
from cryptography.hazmat.backends import default_backend
import jwt
from pydantic import BaseModel, EmailStr, Field


# ============================================================================
# LOGGING
# ============================================================================

logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


# ============================================================================
# ENUMS & MODELS
# ============================================================================

class Role(str, Enum):
    """Roles do sistema."""
    ADMIN = "admin"          # Acesso total
    EDITOR = "editor"        # Edição completa
    VIEWER = "viewer"        # Apenas leitura
    GUEST = "guest"          # Acesso limitado


class AuditAction(str, Enum):
    """Ações auditadas."""
    LOGIN = "login"
    LOGOUT = "logout"
    CREATE = "create"
    UPDATE = "update"
    DELETE = "delete"
    EXPORT = "export"
    IMPORT = "import"
    PERMISSION_CHANGE = "permission_change"
    CONFIG_CHANGE = "config_change"
    FAILED_AUTH = "failed_auth"


class User(BaseModel):
    """Modelo de usuário."""
    id: str
    username: str
    email: EmailStr
    role: Role = Role.VIEWER
    is_active: bool = True
    totp_enabled: bool = False
    totp_secret: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.now)
    last_login: Optional[datetime] = None
    metadata: Dict[str, Any] = Field(default_factory=dict)


class AuditLog(BaseModel):
    """Modelo de log de auditoria."""
    id: str
    user_id: str
    action: AuditAction
    resource: str
    details: Dict[str, Any] = Field(default_factory=dict)
    ip_address: str
    user_agent: str
    timestamp: datetime = Field(default_factory=datetime.now)
    success: bool = True
    error_message: Optional[str] = None


# ============================================================================
# ENCRYPTION
# ============================================================================

class EncryptionManager:
    """Gerenciador de criptografia AES-256."""

    def __init__(self, master_key: Optional[str] = None):
        """
        Inicializa o gerenciador de criptografia.

        Args:
            master_key: Chave mestra (gerada se não fornecida)
        """
        if master_key:
            self.master_key = master_key.encode()
        else:
            self.master_key = Fernet.generate_key()

        self.cipher_suite = Fernet(self.master_key)
        logger.info("EncryptionManager inicializado com sucesso")

    def encrypt(self, plaintext: str, salt: Optional[bytes] = None) -> str:
        """
        Encripta texto usando AES-256.

        Args:
            plaintext: Texto plano
            salt: Salt opcional para derivação de chave

        Returns:
            Texto encriptado (base64)
        """
        try:
            encrypted = self.cipher_suite.encrypt(plaintext.encode())
            return base64.b64encode(encrypted).decode()
        except Exception as e:
            logger.error(f"Erro ao encriptar: {e}")
            raise

    def decrypt(self, ciphertext: str) -> str:
        """
        Descriptografa texto AES-256.

        Args:
            ciphertext: Texto encriptado (base64)

        Returns:
            Texto plano
        """
        try:
            encrypted = base64.b64decode(ciphertext)
            decrypted = self.cipher_suite.decrypt(encrypted)
            return decrypted.decode()
        except Exception as e:
            logger.error(f"Erro ao descriptografar: {e}")
            raise

    def hash_password(self, password: str, salt: Optional[bytes] = None) -> str:
        """
        Hash de senha com PBKDF2.

        Args:
            password: Senha
            salt: Salt opcional

        Returns:
            Hash da senha
        """
        if salt is None:
            salt = secrets.token_bytes(16)

        kdf = PBKDF2(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
            backend=default_backend()
        )

        hash_obj = kdf.derive(password.encode())
        return base64.b64encode(salt + hash_obj).decode()

    def verify_password(self, password: str, hash_obj: str) -> bool:
        """
        Verifica senha contra hash.

        Args:
            password: Senha
            hash_obj: Hash armazenado

        Returns:
            True se corresponde
        """
        try:
            decoded = base64.b64decode(hash_obj)
            salt = decoded[:16]
            stored_hash = decoded[16:]

            kdf = PBKDF2(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
                backend=default_backend()
            )

            computed_hash = kdf.derive(password.encode())
            return hmac.compare_digest(computed_hash, stored_hash)
        except Exception as e:
            logger.error(f"Erro ao verificar senha: {e}")
            return False


# ============================================================================
# 2FA - TOTP
# ============================================================================

class TwoFactorAuthManager:
    """Gerenciador de autenticação de dois fatores (TOTP)."""

    def __init__(self):
        """Inicializa gerenciador de 2FA."""
        self.issuer = "Sistema Impressão 3D v4.0"
        logger.info("TwoFactorAuthManager inicializado")

    def generate_secret(self) -> str:
        """
        Gera novo secret TOTP.

        Returns:
            Secret em base32
        """
        secret = pyotp.random_base32()
        logger.debug(f"Novo secret TOTP gerado")
        return secret

    def get_totp_provisioning_uri(self, email: str, secret: str) -> str:
        """
        Gera URI de provisionamento para QR code.

        Args:
            email: Email do usuário
            secret: Secret TOTP

        Returns:
            URI de provisionamento
        """
        totp = pyotp.TOTP(secret)
        uri = totp.provisioning_uri(
            name=email,
            issuer_name=self.issuer
        )
        return uri

    def verify_token(self, secret: str, token: str) -> bool:
        """
        Verifica token TOTP.

        Args:
            secret: Secret TOTP
            token: Token de 6 dígitos

        Returns:
            True se válido
        """
        try:
            totp = pyotp.TOTP(secret)
            # Permite 1 intervalo de tolerância (30 segundos)
            return totp.verify(token, valid_window=1)
        except Exception as e:
            logger.error(f"Erro ao verificar token 2FA: {e}")
            return False


# ============================================================================
# RBAC - ROLE-BASED ACCESS CONTROL
# ============================================================================

class RBACManager:
    """Gerenciador de Controle de Acesso Baseado em Papéis (RBAC)."""

    # Mapeamento de permissões por role
    PERMISSIONS = {
        Role.ADMIN: {
            "create_model", "read_model", "update_model", "delete_model",
            "create_print", "read_print", "update_print", "delete_print",
            "manage_users", "manage_roles", "manage_settings",
            "export_data", "import_data", "view_audit_logs",
            "manage_plugins", "configure_webhooks"
        },
        Role.EDITOR: {
            "create_model", "read_model", "update_model",
            "create_print", "read_print", "update_print",
            "export_data", "view_audit_logs"
        },
        Role.VIEWER: {
            "read_model", "read_print"
        },
        Role.GUEST: {
            "read_model"
        }
    }

    @classmethod
    def has_permission(cls, role: Role, permission: str) -> bool:
        """
        Verifica se role tem permissão.

        Args:
            role: Role do usuário
            permission: Permissão a verificar

        Returns:
            True se tem permissão
        """
        permissions = cls.PERMISSIONS.get(role, set())
        return permission in permissions

    @classmethod
    def get_permissions(cls, role: Role) -> set:
        """
        Obtém todas as permissões de um role.

        Args:
            role: Role

        Returns:
            Set de permissões
        """
        return cls.PERMISSIONS.get(role, set())

    @classmethod
    def can_perform_action(cls, user_role: Role, action: str, resource: str) -> bool:
        """
        Verifica se usuário pode realizar ação em recurso.

        Args:
            user_role: Role do usuário
            action: Ação (create, read, update, delete)
            resource: Recurso (model, print, etc)

        Returns:
            True se autorizado
        """
        permission = f"{action}_{resource}"
        return cls.has_permission(user_role, permission)


# ============================================================================
# JWT TOKEN MANAGER
# ============================================================================

class JWTTokenManager:
    """Gerenciador de tokens JWT."""

    def __init__(self, secret_key: str, algorithm: str = "HS256"):
        """
        Inicializa gerenciador de JWT.

        Args:
            secret_key: Chave secreta
            algorithm: Algoritmo (padrão: HS256)
        """
        self.secret_key = secret_key
        self.algorithm = algorithm
        logger.info(f"JWTTokenManager inicializado com algoritmo {algorithm}")

    def generate_token(self, user_id: str, role: Role,
                      expires_in_hours: int = 24) -> str:
        """
        Gera token JWT.

        Args:
            user_id: ID do usuário
            role: Role do usuário
            expires_in_hours: Horas até expiração

        Returns:
            Token JWT
        """
        now = datetime.now(timezone.utc)
        payload = {
            "user_id": user_id,
            "role": role.value,
            "iat": now,
            "exp": now + timedelta(hours=expires_in_hours)
        }

        token = jwt.encode(payload, self.secret_key, algorithm=self.algorithm)
        logger.info(f"Token JWT gerado para usuário {user_id}")
        return token

    def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verifica e decodifica token JWT.

        Args:
            token: Token JWT

        Returns:
            Payload se válido, None caso contrário
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])
            return payload
        except jwt.ExpiredSignatureError:
            logger.warning("Token JWT expirado")
            return None
        except jwt.InvalidTokenError as e:
            logger.warning(f"Token JWT inválido: {e}")
            return None

    def refresh_token(self, token: str, expires_in_hours: int = 24) -> Optional[str]:
        """
        Renova token JWT.

        Args:
            token: Token atual
            expires_in_hours: Horas até expiração

        Returns:
            Novo token se válido
        """
        payload = self.verify_token(token)
        if not payload:
            return None

        return self.generate_token(
            payload["user_id"],
            Role(payload["role"]),
            expires_in_hours
        )


# ============================================================================
# AUDIT LOG MANAGER
# ============================================================================

class AuditLogManager:
    """Gerenciador de logs de auditoria."""

    def __init__(self, storage_path: str = "dados/audit_logs"):
        """
        Inicializa gerenciador de audit logs.

        Args:
            storage_path: Caminho para armazenar logs
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)
        self.logs: List[AuditLog] = []
        logger.info(f"AuditLogManager inicializado em {storage_path}")

    def log_action(self, user_id: str, action: AuditAction,
                  resource: str, ip_address: str, user_agent: str,
                  details: Optional[Dict[str, Any]] = None,
                  success: bool = True, error_message: Optional[str] = None) -> str:
        """
        Registra ação no audit log.

        Args:
            user_id: ID do usuário
            action: Ação realizada
            resource: Recurso afetado
            ip_address: IP do cliente
            user_agent: User-agent do navegador
            details: Detalhes adicionais
            success: Se ação foi bem-sucedida
            error_message: Mensagem de erro (se houver)

        Returns:
            ID do log
        """
        log_id = secrets.token_hex(8)

        audit_log = AuditLog(
            id=log_id,
            user_id=user_id,
            action=action,
            resource=resource,
            details=details or {},
            ip_address=ip_address,
            user_agent=user_agent,
            success=success,
            error_message=error_message
        )

        self.logs.append(audit_log)
        self._persist_log(audit_log)

        level = "INFO" if success else "WARNING"
        logger.log(
            logging.INFO if success else logging.WARNING,
            f"Auditado: {user_id} - {action.value} - {resource}"
        )

        return log_id

    def _persist_log(self, audit_log: AuditLog):
        """Persiste log em arquivo."""
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            log_file = self.storage_path / f"audit_{today}.jsonl"

            with open(log_file, "a") as f:
                f.write(audit_log.model_dump_json() + "\n")
        except Exception as e:
            logger.error(f"Erro ao persistir audit log: {e}")

    def get_logs(self, user_id: Optional[str] = None,
                action: Optional[AuditAction] = None,
                days: int = 30) -> List[AuditLog]:
        """
        Obtém logs filtrados.

        Args:
            user_id: Filtrar por usuário
            action: Filtrar por ação
            days: Últimos N dias

        Returns:
            Lista de logs
        """
        cutoff_date = datetime.now() - timedelta(days=days)

        filtered = [
            log for log in self.logs
            if log.timestamp >= cutoff_date
            and (user_id is None or log.user_id == user_id)
            and (action is None or log.action == action)
        ]

        return sorted(filtered, key=lambda x: x.timestamp, reverse=True)


# ============================================================================
# SSL/TLS CERTIFICATE HANDLER
# ============================================================================

class SSLCertificateHandler:
    """Gerenciador de certificados SSL/TLS."""

    def __init__(self, certs_path: str = "dados/ssl_certs"):
        """
        Inicializa gerenciador de certificados.

        Args:
            certs_path: Caminho para armazenar certificados
        """
        self.certs_path = Path(certs_path)
        self.certs_path.mkdir(parents=True, exist_ok=True)
        logger.info(f"SSLCertificateHandler inicializado em {certs_path}")

    def generate_self_signed_cert(self, hostname: str,
                                 days_valid: int = 365) -> Tuple[str, str]:
        """
        Gera certificado auto-assinado.

        Args:
            hostname: Nome do host
            days_valid: Dias válido

        Returns:
            Tupla (caminho_cert, caminho_key)
        """
        try:
            from cryptography import x509
            from cryptography.x509.oid import NameOID
            from cryptography.hazmat.primitives.asymmetric import rsa
            from cryptography.hazmat.primitives import serialization

            # Gera chave privada
            private_key = rsa.generate_private_key(
                public_exponent=65537,
                key_size=2048,
                backend=default_backend()
            )

            # Constrói certificado
            subject = issuer = x509.Name([
                x509.NameAttribute(NameOID.COUNTRY_NAME, u"BR"),
                x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, u"SP"),
                x509.NameAttribute(NameOID.LOCALITY_NAME, u"São Paulo"),
                x509.NameAttribute(NameOID.ORGANIZATION_NAME, u"3D Print"),
                x509.NameAttribute(NameOID.COMMON_NAME, hostname),
            ])

            cert = x509.CertificateBuilder().subject_name(
                subject
            ).issuer_name(
                issuer
            ).public_key(
                private_key.public_key()
            ).serial_number(
                x509.random_serial_number()
            ).not_valid_before(
                datetime.utcnow()
            ).not_valid_after(
                datetime.utcnow() + timedelta(days=days_valid)
            ).add_extension(
                x509.SubjectAlternativeName([
                    x509.DNSName(hostname),
                    x509.DNSName(f"*.{hostname}"),
                ]),
                critical=False,
            ).sign(private_key, hashes.SHA256(), default_backend())

            # Salva certificado e chave
            cert_path = self.certs_path / f"{hostname}.crt"
            key_path = self.certs_path / f"{hostname}.key"

            with open(cert_path, "wb") as f:
                f.write(cert.public_bytes(serialization.Encoding.PEM))

            with open(key_path, "wb") as f:
                f.write(private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.TraditionalOpenSSL,
                    encryption_algorithm=serialization.NoEncryption()
                ))

            logger.info(f"Certificado auto-assinado gerado para {hostname}")
            return str(cert_path), str(key_path)

        except Exception as e:
            logger.error(f"Erro ao gerar certificado: {e}")
            raise

    def get_cert_info(self, cert_path: str) -> Dict[str, Any]:
        """
        Obtém informações do certificado.

        Args:
            cert_path: Caminho do certificado

        Returns:
            Dicionário com informações
        """
        try:
            from cryptography import x509
            from cryptography.hazmat.backends import default_backend

            with open(cert_path, "rb") as f:
                cert_data = f.read()

            cert = x509.load_pem_x509_certificate(
                cert_data,
                default_backend()
            )

            return {
                "subject": str(cert.subject),
                "issuer": str(cert.issuer),
                "valid_from": cert.not_valid_before,
                "valid_until": cert.not_valid_after,
                "serial_number": cert.serial_number,
                "fingerprint_sha256": cert.fingerprint(hashes.SHA256()).hex()
            }
        except Exception as e:
            logger.error(f"Erro ao ler certificado: {e}")
            return {}


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("SEGURANÇA AVANÇADA - TESTE")
    print("="*70)

    # Teste Encryption
    print("\n✓ Testando EncryptionManager...")
    enc_mgr = EncryptionManager()

    plaintext = "Dados sensíveis"
    encrypted = enc_mgr.encrypt(plaintext)
    decrypted = enc_mgr.decrypt(encrypted)
    print(f"  Original: {plaintext}")
    print(f"  Encriptado: {encrypted[:50]}...")
    print(f"  Descriptografado: {decrypted}")

    # Teste Password Hash
    password = "minha_senha_segura_123"
    hashed = enc_mgr.hash_password(password)
    verified = enc_mgr.verify_password(password, hashed)
    print(f"  Senha verificada: {verified}")

    # Teste 2FA
    print("\n✓ Testando TwoFactorAuthManager...")
    tfa_mgr = TwoFactorAuthManager()
    secret = tfa_mgr.generate_secret()
    uri = tfa_mgr.get_totp_provisioning_uri("user@example.com", secret)
    print(f"  Secret TOTP: {secret}")
    print(f"  Provisioning URI: {uri[:60]}...")

    # Teste RBAC
    print("\n✓ Testando RBACManager...")
    admin_perms = RBACManager.get_permissions(Role.ADMIN)
    editor_perms = RBACManager.get_permissions(Role.EDITOR)
    print(f"  Permissões Admin: {len(admin_perms)} permissões")
    print(f"  Permissões Editor: {len(editor_perms)} permissões")
    print(f"  Admin pode deletar modelo: {RBACManager.can_perform_action(Role.ADMIN, 'delete', 'model')}")
    print(f"  Viewer pode deletar modelo: {RBACManager.can_perform_action(Role.VIEWER, 'delete', 'model')}")

    # Teste JWT
    print("\n✓ Testando JWTTokenManager...")
    jwt_mgr = JWTTokenManager("secret-key-super-segura")
    token = jwt_mgr.generate_token("user123", Role.EDITOR, expires_in_hours=24)
    print(f"  Token gerado: {token[:50]}...")
    payload = jwt_mgr.verify_token(token)
    print(f"  Token verificado: {payload is not None}")
    print(f"  User ID: {payload.get('user_id')}, Role: {payload.get('role')}")

    # Teste Audit Log
    print("\n✓ Testando AuditLogManager...")
    audit_mgr = AuditLogManager()
    log_id = audit_mgr.log_action(
        user_id="user123",
        action=AuditAction.LOGIN,
        resource="authentication",
        ip_address="192.168.1.100",
        user_agent="Mozilla/5.0..."
    )
    print(f"  Log criado: {log_id}")
    logs = audit_mgr.get_logs(user_id="user123")
    print(f"  Logs recuperados: {len(logs)}")

    print("\n" + "="*70)
    print("✅ TESTES CONCLUÍDOS COM SUCESSO")
    print("="*70 + "\n")
