"""
Sistema de Autenticação - JWT + Permissões

Gerencia usuários, login, tokens e permissões.
"""

import hashlib
import secrets
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from pathlib import Path
import json
import jwt


class UsuarioAuth:
    """Modelo de usuário com autenticação."""

    def __init__(self, id: int, username: str, email: str, senha_hash: str,
                 role: str = "user", ativo: bool = True):
        """
        Args:
            id: ID do usuário
            username: Nome de usuário
            email: Email
            senha_hash: Hash da senha
            role: Papel (admin, editor, viewer)
            ativo: Se está ativo
        """
        self.id = id
        self.username = username
        self.email = email
        self.senha_hash = senha_hash
        self.role = role
        self.ativo = ativo
        self.data_criacao = datetime.now()
        self.ultimo_login = None

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "id": self.id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "ativo": self.ativo,
            "data_criacao": self.data_criacao.isoformat(),
            "ultimo_login": self.ultimo_login.isoformat() if self.ultimo_login else None
        }


class GerenciadorAutenticacao:
    """Gerenciador de autenticação e usuários."""

    def __init__(self, caminho_db: str = "dados/usuarios.json",
                 secret_key: str = None):
        """
        Args:
            caminho_db: Caminho do arquivo JSON com usuários
            secret_key: Chave secreta para JWT
        """
        self.caminho_db = Path(caminho_db)
        self.caminho_db.parent.mkdir(parents=True, exist_ok=True)

        self.secret_key = secret_key or "sua-chave-secreta-mude-em-producao"
        self.usuarios: Dict[str, UsuarioAuth] = {}
        self.tokens_bloqueados: set = set()

        self._carregar_usuarios()
        self._criar_admin_padrao()

    def _carregar_usuarios(self):
        """Carrega usuários do arquivo."""
        if self.caminho_db.exists():
            try:
                with open(self.caminho_db, 'r', encoding='utf-8') as f:
                    dados = json.load(f)

                for username, user_data in dados.items():
                    usuario = UsuarioAuth(
                        id=user_data.get("id"),
                        username=username,
                        email=user_data.get("email"),
                        senha_hash=user_data.get("senha_hash"),
                        role=user_data.get("role", "user"),
                        ativo=user_data.get("ativo", True)
                    )

                    if user_data.get("ultimo_login"):
                        usuario.ultimo_login = datetime.fromisoformat(user_data["ultimo_login"])

                    self.usuarios[username] = usuario
            except Exception as e:
                print(f"Erro ao carregar usuários: {e}")

    def _salvar_usuarios(self):
        """Salva usuários no arquivo."""
        try:
            dados = {}

            for username, usuario in self.usuarios.items():
                dados[username] = {
                    "id": usuario.id,
                    "email": usuario.email,
                    "senha_hash": usuario.senha_hash,
                    "role": usuario.role,
                    "ativo": usuario.ativo,
                    "data_criacao": usuario.data_criacao.isoformat(),
                    "ultimo_login": usuario.ultimo_login.isoformat() if usuario.ultimo_login else None
                }

            with open(self.caminho_db, 'w', encoding='utf-8') as f:
                json.dump(dados, f, indent=2, ensure_ascii=False)

        except Exception as e:
            print(f"Erro ao salvar usuários: {e}")

    def _criar_admin_padrao(self):
        """Cria usuário admin padrão se não existir."""
        if "admin" not in self.usuarios:
            self.criar_usuario(
                username="admin",
                email="admin@sistema.local",
                senha="admin123",
                role="admin"
            )
            print("✓ Usuário admin criado (senha: admin123)")

    def _hash_senha(self, senha: str) -> str:
        """Gera hash da senha."""
        salt = secrets.token_hex(16)
        hash_obj = hashlib.pbkdf2_hmac('sha256', senha.encode(), salt.encode(), 100000)
        return f"{salt}${hash_obj.hex()}"

    def _verificar_senha(self, senha: str, hash_armazenado: str) -> bool:
        """Verifica senha contra hash."""
        try:
            salt, hash_armazenado_hex = hash_armazenado.split('$')
            hash_obj = hashlib.pbkdf2_hmac('sha256', senha.encode(), salt.encode(), 100000)
            return hash_obj.hex() == hash_armazenado_hex
        except:
            return False

    def criar_usuario(self, username: str, email: str, senha: str,
                     role: str = "user") -> bool:
        """Cria novo usuário."""
        if username in self.usuarios:
            return False

        novo_id = max([u.id for u in self.usuarios.values()], default=0) + 1

        usuario = UsuarioAuth(
            id=novo_id,
            username=username,
            email=email,
            senha_hash=self._hash_senha(senha),
            role=role
        )

        self.usuarios[username] = usuario
        self._salvar_usuarios()

        return True

    def autenticar(self, username: str, senha: str) -> Optional[str]:
        """
        Autentica usuário e retorna token JWT.

        Args:
            username: Nome de usuário
            senha: Senha

        Returns:
            Token JWT se sucesso, None caso contrário
        """
        usuario = self.usuarios.get(username)

        if not usuario or not usuario.ativo:
            return None

        if not self._verificar_senha(senha, usuario.senha_hash):
            return None

        # Atualizar último login
        usuario.ultimo_login = datetime.now()
        self._salvar_usuarios()

        # Gerar token JWT
        payload = {
            "id": usuario.id,
            "username": usuario.username,
            "email": usuario.email,
            "role": usuario.role,
            "iat": datetime.utcnow(),
            "exp": datetime.utcnow() + timedelta(hours=24)
        }

        token = jwt.encode(payload, self.secret_key, algorithm="HS256")

        return token

    def verificar_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verifica validade do token JWT.

        Args:
            token: Token JWT

        Returns:
            Payload do token se válido, None caso contrário
        """
        if token in self.tokens_bloqueados:
            return None

        try:
            payload = jwt.decode(token, self.secret_key, algorithms=["HS256"])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    def bloquear_token(self, token: str):
        """Bloqueia um token (logout)."""
        self.tokens_bloqueados.add(token)

    def obter_usuario(self, username: str) -> Optional[UsuarioAuth]:
        """Obtém usuário por username."""
        return self.usuarios.get(username)

    def listar_usuarios(self, apenas_ativos: bool = True) -> List[Dict]:
        """Lista usuários."""
        usuarios = []

        for usuario in self.usuarios.values():
            if apenas_ativos and not usuario.ativo:
                continue

            usuarios.append(usuario.to_dict())

        return usuarios

    def atualizar_permissao(self, username: str, nova_role: str) -> bool:
        """Atualiza papel de um usuário."""
        usuario = self.usuarios.get(username)

        if not usuario:
            return False

        usuario.role = nova_role
        self._salvar_usuarios()

        return True

    def desativar_usuario(self, username: str) -> bool:
        """Desativa um usuário."""
        usuario = self.usuarios.get(username)

        if not usuario:
            return False

        usuario.ativo = False
        self._salvar_usuarios()

        return True

    def ativar_usuario(self, username: str) -> bool:
        """Ativa um usuário desativado."""
        usuario = self.usuarios.get(username)

        if not usuario:
            return False

        usuario.ativo = True
        self._salvar_usuarios()

        return True

    def alterar_senha(self, username: str, senha_atual: str,
                     senha_nova: str) -> bool:
        """Altera senha de um usuário."""
        usuario = self.usuarios.get(username)

        if not usuario:
            return False

        if not self._verificar_senha(senha_atual, usuario.senha_hash):
            return False

        usuario.senha_hash = self._hash_senha(senha_nova)
        self._salvar_usuarios()

        return True

    def resetar_senha(self, username: str, nova_senha: str) -> bool:
        """Reseta senha (admin)."""
        usuario = self.usuarios.get(username)

        if not usuario:
            return False

        usuario.senha_hash = self._hash_senha(nova_senha)
        self._salvar_usuarios()

        return True


class PermissaoManager:
    """Gerenciador de permissões baseado em roles."""

    PERMISSOES = {
        "admin": [
            "ler_modelos",
            "criar_modelos",
            "deletar_modelos",
            "ler_impressoes",
            "criar_impressoes",
            "atualizar_impressoes",
            "ler_presets",
            "criar_presets",
            "deletar_presets",
            "ler_alertas",
            "criar_alertas",
            "ler_backup",
            "criar_backup",
            "restaurar_backup",
            "gerenciar_usuarios",
            "ler_relatorios"
        ],
        "editor": [
            "ler_modelos",
            "criar_modelos",
            "ler_impressoes",
            "criar_impressoes",
            "atualizar_impressoes",
            "ler_presets",
            "criar_presets",
            "ler_alertas",
            "ler_backup",
            "ler_relatorios"
        ],
        "viewer": [
            "ler_modelos",
            "ler_impressoes",
            "ler_presets",
            "ler_alertas",
            "ler_relatorios"
        ]
    }

    @classmethod
    def tem_permissao(cls, role: str, acao: str) -> bool:
        """Verifica se role tem permissão para ação."""
        permissoes = cls.PERMISSOES.get(role, [])
        return acao in permissoes

    @classmethod
    def obter_permissoes(cls, role: str) -> List[str]:
        """Obtém todas as permissões de um role."""
        return cls.PERMISSOES.get(role, [])


class LoginRequest:
    """Modelo de requisição de login."""

    def __init__(self, username: str, password: str):
        self.username = username
        self.password = password


class RegistroRequest:
    """Modelo de requisição de registro."""

    def __init__(self, username: str, email: str, password: str):
        self.username = username
        self.email = email
        self.password = password
