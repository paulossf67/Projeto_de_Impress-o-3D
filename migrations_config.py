"""
Database Migrations - Alembic Configuration

Gerenciamento de versionamento de schema do banco de dados.
"""

import os
from pathlib import Path
from alembic import command
from alembic.config import Config as AlembicConfig
from logging_config import logger_db


class MigrationsManager:
    """Gerenciador de migrações de banco de dados."""

    def __init__(self, database_url: str = None, migrations_dir: str = "alembic"):
        """
        Args:
            database_url: URL do banco de dados
            migrations_dir: Diretório de migrações
        """
        self.database_url = database_url or os.getenv(
            "DATABASE_URL",
            "sqlite:///./dados/impressoes_3d.db"
        )
        self.migrations_dir = Path(migrations_dir)
        self.alembic_config = self._setup_alembic()

    def _setup_alembic(self) -> AlembicConfig:
        """Configura Alembic."""
        config = AlembicConfig(str(self.migrations_dir / "alembic.ini"))
        config.set_main_option("sqlalchemy.url", self.database_url)
        config.set_main_option("script_location", str(self.migrations_dir))
        return config

    def init(self) -> bool:
        """Inicializa estrutura de migrações."""
        try:
            if self.migrations_dir.exists():
                logger_db.warning("Migrations directory já existe")
                return False

            command.init(self.alembic_config, str(self.migrations_dir))
            logger_db.info("Migrations inicializado")
            return True
        except Exception as e:
            logger_db.error(f"Erro ao inicializar migrations: {e}")
            return False

    def create_migration(self, message: str) -> bool:
        """
        Cria nova migração.

        Args:
            message: Descrição da migração

        Returns:
            True se sucesso
        """
        try:
            command.revision(
                self.alembic_config,
                autogenerate=True,
                message=message
            )
            logger_db.info(f"Migração criada: {message}")
            return True
        except Exception as e:
            logger_db.error(f"Erro ao criar migração: {e}")
            return False

    def upgrade(self, revision: str = "head") -> bool:
        """
        Aplica migrações até a revisão especificada.

        Args:
            revision: Revisão alvo (default: head = última)

        Returns:
            True se sucesso
        """
        try:
            command.upgrade(self.alembic_config, revision)
            logger_db.info(f"Migração aplicada até: {revision}")
            return True
        except Exception as e:
            logger_db.error(f"Erro ao aplicar migração: {e}")
            return False

    def downgrade(self, revision: str) -> bool:
        """
        Reverte migrações até a revisão especificada.

        Args:
            revision: Revisão alvo

        Returns:
            True se sucesso
        """
        try:
            command.downgrade(self.alembic_config, revision)
            logger_db.info(f"Migração revertida para: {revision}")
            return True
        except Exception as e:
            logger_db.error(f"Erro ao reverter migração: {e}")
            return False

    def current(self) -> str:
        """Obtém versão atual do banco."""
        try:
            version = command.current(self.alembic_config)
            return str(version)
        except Exception as e:
            logger_db.error(f"Erro ao obter versão: {e}")
            return "unknown"

    def history(self) -> bool:
        """Mostra histórico de migrações."""
        try:
            command.history(self.alembic_config)
            return True
        except Exception as e:
            logger_db.error(f"Erro ao obter histórico: {e}")
            return False


# ============================================================================
# MIGRAÇÕES INICIAIS
# ============================================================================

INITIAL_MIGRATIONS = {
    "001_initial_schema.py": """
\"\"\"Initial schema creation.\"\"\"

from alembic import op
import sqlalchemy as sa


def upgrade():
    \"\"\"Create initial tables.\"\"\"
    op.create_table(
        'modelos',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('tipo', sa.String(50), nullable=False),
        sa.Column('nome', sa.String(255), nullable=False),
        sa.Column('descricao', sa.String(500), nullable=True),
        sa.Column('caminho_arquivo', sa.String(500), nullable=True),
        sa.Column('tamanho_mb', sa.Float(), nullable=True),
        sa.Column('data_criacao', sa.DateTime(), nullable=True),
        sa.Column('parametros', sa.JSON(), nullable=True),
        sa.Column('metadados', sa.JSON(), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(op.f('ix_modelos_tipo'), 'modelos', ['tipo'], unique=False)
    op.create_index(op.f('ix_modelos_data_criacao'), 'modelos', ['data_criacao'], unique=False)


def downgrade():
    \"\"\"Drop initial tables.\"\"\"
    op.drop_index(op.f('ix_modelos_data_criacao'), table_name='modelos')
    op.drop_index(op.f('ix_modelos_tipo'), table_name='modelos')
    op.drop_table('modelos')
""",

    "002_add_impressoes_table.py": """
\"\"\"Add impressoes table.\"\"\"

from alembic import op
import sqlalchemy as sa


def upgrade():
    \"\"\"Create impressoes table.\"\"\"
    op.create_table(
        'impressoes',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('modelo_id', sa.Integer(), nullable=False),
        sa.Column('data_inicio', sa.DateTime(), nullable=True),
        sa.Column('data_fim', sa.DateTime(), nullable=True),
        sa.Column('status', sa.String(50), nullable=True),
        sa.Column('tempo_horas', sa.Float(), nullable=True),
        sa.Column('peso_gramas', sa.Float(), nullable=True),
        sa.Column('material', sa.String(50), nullable=True),
        sa.Column('impressora', sa.String(100), nullable=True),
        sa.Column('notas', sa.String(500), nullable=True),
        sa.ForeignKeyConstraint(['modelo_id'], ['modelos.id'], ),
        sa.PrimaryKeyConstraint('id')
    )

    op.create_index(op.f('ix_impressoes_modelo_id'), 'impressoes', ['modelo_id'], unique=False)
    op.create_index(op.f('ix_impressoes_status'), 'impressoes', ['status'], unique=False)


def downgrade():
    \"\"\"Drop impressoes table.\"\"\"
    op.drop_index(op.f('ix_impressoes_status'), table_name='impressoes')
    op.drop_index(op.f('ix_impressoes_modelo_id'), table_name='impressoes')
    op.drop_table('impressoes')
""",
}


if __name__ == "__main__":
    print("\n" + "="*70)
    print("MIGRATIONS - TESTE")
    print("="*70)

    manager = MigrationsManager()

    print(f"\nBanco de dados: {manager.database_url}")
    print(f"Versão atual: {manager.current()}")
    print("\n✓ Migrations manager criado")
    print("="*70 + "\n")
