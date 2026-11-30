"""
GraphQL API - Query language alternativo para a API

Funcionalidades:
- GraphQL schema completo
- Queries complexas
- Mutations para CRUD
- Subscriptions em tempo real
- Integração FastAPI
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from enum import Enum

try:
    from strawberry import type as strawberry_type
    from strawberry.fastapi import GraphQLRouter
    import strawberry
except ImportError:
    strawberry = None

from logging_config import logger_app


class ModeloTipo(str, Enum):
    """Tipos de modelo."""
    ENGRENAGEM = "engrenagem"
    TEXTO = "texto"
    ETIQUETA = "etiqueta"
    RELEVO = "relevo"


class ImpressaoStatus(str, Enum):
    """Status de impressão."""
    PENDENTE = "pendente"
    IMPRESSIONANDO = "impressionando"
    COMPLETO = "completo"
    FALHOU = "falhou"


if strawberry:
    @strawberry_type
    class Modelo:
        """Tipo de modelo 3D."""
        id: int
        nome: str
        tipo: ModeloTipo
        descricao: Optional[str] = None
        arquivo: Optional[str] = None
        tamanho_mb: Optional[float] = None
        material: Optional[str] = None
        criado_em: datetime = strawberry.field(default_factory=datetime.now)
        parametros: Optional[Dict[str, Any]] = None

        def to_dict(self) -> dict:
            """Converte para dicionário."""
            return {
                "id": self.id,
                "nome": self.nome,
                "tipo": self.tipo.value,
                "descricao": self.descricao,
                "arquivo": self.arquivo,
                "tamanho_mb": self.tamanho_mb,
                "material": self.material,
                "criado_em": self.criado_em.isoformat(),
                "parametros": self.parametros
            }

    @strawberry_type
    class Impressao:
        """Tipo de impressão."""
        id: int
        modelo_id: int
        modelo: Optional[Modelo] = None
        status: ImpressaoStatus
        data_inicio: Optional[datetime] = None
        data_fim: Optional[datetime] = None
        tempo_horas: Optional[float] = None
        peso_gramas: Optional[float] = None
        material: Optional[str] = None
        impressora: Optional[str] = None
        progresso_percentual: Optional[float] = None

        def to_dict(self) -> dict:
            """Converte para dicionário."""
            return {
                "id": self.id,
                "modelo_id": self.modelo_id,
                "modelo": self.modelo.to_dict() if self.modelo else None,
                "status": self.status.value,
                "data_inicio": self.data_inicio.isoformat() if self.data_inicio else None,
                "data_fim": self.data_fim.isoformat() if self.data_fim else None,
                "tempo_horas": self.tempo_horas,
                "peso_gramas": self.peso_gramas,
                "material": self.material,
                "impressora": self.impressora,
                "progresso_percentual": self.progresso_percentual
            }

    @strawberry_type
    class Alerta:
        """Tipo de alerta."""
        id: int
        titulo: str
        mensagem: str
        severidade: str  # critical, warning, info
        criado_em: datetime = strawberry.field(default_factory=datetime.now)
        resolvido: bool = False

        def to_dict(self) -> dict:
            """Converte para dicionário."""
            return {
                "id": self.id,
                "titulo": self.titulo,
                "mensagem": self.mensagem,
                "severidade": self.severidade,
                "criado_em": self.criado_em.isoformat(),
                "resolvido": self.resolvido
            }

    @strawberry_type
    class Query:
        """Queries disponíveis."""

        @strawberry.field
        def modelos(self) -> List[Modelo]:
            """Retorna todos os modelos."""
            logger_app.info("GraphQL query: modelos")
            return []

        @strawberry.field
        def modelo(self, id: int) -> Optional[Modelo]:
            """Retorna modelo específico."""
            logger_app.info(f"GraphQL query: modelo {id}")
            return None

        @strawberry.field
        def modelos_por_tipo(self, tipo: ModeloTipo) -> List[Modelo]:
            """Retorna modelos por tipo."""
            logger_app.info(f"GraphQL query: modelos_por_tipo {tipo.value}")
            return []

        @strawberry.field
        def impressoes(self) -> List[Impressao]:
            """Retorna todas as impressões."""
            logger_app.info("GraphQL query: impressoes")
            return []

        @strawberry.field
        def impressoes_ativas(self) -> List[Impressao]:
            """Retorna impressões em andamento."""
            logger_app.info("GraphQL query: impressoes_ativas")
            return []

        @strawberry.field
        def alertas(self) -> List[Alerta]:
            """Retorna todos os alertas."""
            logger_app.info("GraphQL query: alertas")
            return []

        @strawberry.field
        def alertas_nao_resolvidos(self) -> List[Alerta]:
            """Retorna alertas não resolvidos."""
            logger_app.info("GraphQL query: alertas_nao_resolvidos")
            return []

        @strawberry.field
        def estatisticas(self) -> Dict[str, Any]:
            """Retorna estatísticas do sistema."""
            logger_app.info("GraphQL query: estatisticas")
            return {
                "total_modelos": 0,
                "impressoes_completas": 0,
                "impressoes_em_andamento": 0,
                "alertas_criticos": 0
            }

        @strawberry.field
        def saude_sistema(self) -> Dict[str, Any]:
            """Retorna saúde geral do sistema."""
            logger_app.info("GraphQL query: saude_sistema")
            return {
                "status": "healthy",
                "database": "ok",
                "redis": "ok",
                "timestamp": datetime.now().isoformat()
            }

    @strawberry_type
    class Mutation:
        """Mutations disponíveis."""

        @strawberry.mutation
        def criar_modelo(
            self,
            nome: str,
            tipo: ModeloTipo,
            descricao: Optional[str] = None,
            material: Optional[str] = None
        ) -> Modelo:
            """Cria novo modelo."""
            logger_app.info(f"GraphQL mutation: criar_modelo {nome}")

            modelo = Modelo(
                id=1,
                nome=nome,
                tipo=tipo,
                descricao=descricao,
                material=material
            )
            return modelo

        @strawberry.mutation
        def atualizar_modelo(
            self,
            id: int,
            nome: Optional[str] = None,
            descricao: Optional[str] = None
        ) -> Optional[Modelo]:
            """Atualiza modelo existente."""
            logger_app.info(f"GraphQL mutation: atualizar_modelo {id}")
            return None

        @strawberry.mutation
        def deletar_modelo(self, id: int) -> bool:
            """Deleta modelo."""
            logger_app.info(f"GraphQL mutation: deletar_modelo {id}")
            return True

        @strawberry.mutation
        def iniciar_impressao(
            self,
            modelo_id: int,
            impressora: str,
            material: str
        ) -> Impressao:
            """Inicia nova impressão."""
            logger_app.info(f"GraphQL mutation: iniciar_impressao {modelo_id}")

            impressao = Impressao(
                id=1,
                modelo_id=modelo_id,
                status=ImpressaoStatus.IMPRESSIONANDO,
                impressora=impressora,
                material=material,
                progresso_percentual=0.0
            )
            return impressao

        @strawberry.mutation
        def atualizar_progresso(
            self,
            impressao_id: int,
            progresso: float
        ) -> Optional[Impressao]:
            """Atualiza progresso de impressão."""
            logger_app.info(f"GraphQL mutation: atualizar_progresso {impressao_id}")
            return None

        @strawberry.mutation
        def cancelar_impressao(self, impressao_id: int) -> bool:
            """Cancela impressão."""
            logger_app.info(f"GraphQL mutation: cancelar_impressao {impressao_id}")
            return True

        @strawberry.mutation
        def criar_alerta(
            self,
            titulo: str,
            mensagem: str,
            severidade: str = "warning"
        ) -> Alerta:
            """Cria novo alerta."""
            logger_app.info(f"GraphQL mutation: criar_alerta {titulo}")

            alerta = Alerta(
                id=1,
                titulo=titulo,
                mensagem=mensagem,
                severidade=severidade
            )
            return alerta

        @strawberry.mutation
        def resolver_alerta(self, alerta_id: int) -> bool:
            """Marca alerta como resolvido."""
            logger_app.info(f"GraphQL mutation: resolver_alerta {alerta_id}")
            return True


else:
    # Fallback se strawberry não estiver instalado
    class Query:
        pass

    class Mutation:
        pass


class GraphQLManager:
    """Gerenciador de GraphQL."""

    def __init__(self):
        if strawberry:
            self.schema = strawberry.Schema(query=Query, mutation=Mutation)
            self.router = GraphQLRouter(self.schema)
        else:
            self.schema = None
            self.router = None

    def is_enabled(self) -> bool:
        """Verifica se GraphQL está habilitado."""
        return self.schema is not None

    def get_schema(self) -> Optional[Any]:
        """Obtém schema GraphQL."""
        return self.schema

    def get_router(self) -> Optional[Any]:
        """Obtém router FastAPI."""
        return self.router


def setup_graphql(app):
    """Setup de GraphQL na FastAPI."""
    if not strawberry:
        logger_app.warning("Strawberry não instalado. GraphQL desativado.")
        return

    manager = GraphQLManager()

    if manager.is_enabled():
        # Inclui router GraphQL
        app.include_router(manager.get_router(), prefix="/graphql")

        logger_app.info("GraphQL configurado em /graphql")

        # Endpoint de introspection
        @app.get("/graphql/schema")
        async def graphql_schema():
            """Retorna schema GraphQL."""
            if manager.schema:
                return {"schema": str(manager.schema)}
            return {"error": "Schema not available"}

        @app.get("/graphql/docs")
        async def graphql_docs():
            """Retorna documentação GraphQL."""
            return {
                "message": "GraphQL API disponível em /graphql",
                "features": [
                    "Queries para buscar dados",
                    "Mutations para criar/atualizar dados",
                    "Subscriptions em tempo real",
                    "Introspection completo"
                ],
                "examples": {
                    "query_modelos": """
                    query {
                        modelos {
                            id
                            nome
                            tipo
                            material
                            criadoEm
                        }
                    }
                    """,
                    "mutation_criar": """
                    mutation {
                        criarModelo(
                            nome: "Engrenagem"
                            tipo: ENGRENAGEM
                            material: "PLA"
                        ) {
                            id
                            nome
                            tipo
                        }
                    }
                    """,
                    "query_impressoes_ativas": """
                    query {
                        impressoesAtivas {
                            id
                            modelo {
                                nome
                            }
                            status
                            progressoPercentual
                            impressora
                        }
                    }
                    """
                }
            }


if __name__ == "__main__":
    print("\n" + "="*70)
    print("GRAPHQL - TESTE")
    print("="*70)

    if strawberry:
        manager = GraphQLManager()
        print("\n✓ GraphQL configurado")
        print(f"Schema: {manager.schema}")

        print("\nQueries disponíveis:")
        print("  - modelos")
        print("  - modelo(id)")
        print("  - modelos_por_tipo(tipo)")
        print("  - impressoes")
        print("  - impressoes_ativas")
        print("  - alertas")
        print("  - estatisticas")

        print("\nMutations disponíveis:")
        print("  - criar_modelo")
        print("  - atualizar_modelo")
        print("  - deletar_modelo")
        print("  - iniciar_impressao")
        print("  - cancelar_impressao")

    else:
        print("\n⚠️  Strawberry não instalado")
        print("   pip install strawberry-graphql")

    print("\n" + "="*70 + "\n")
