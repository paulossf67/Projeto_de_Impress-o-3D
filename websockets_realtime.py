"""
WebSockets - Comunicação em Tempo Real

Dashboard live, alertas instantâneos e status em tempo real.
"""

import asyncio
import json
from typing import Set, Dict, Any, Callable
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))

try:
    from fastapi import WebSocket, WebSocketDisconnect
    from fastapi import FastAPI, WebSocketException
except ImportError:
    print("⚠️ FastAPI não instalado. WebSocket desabilitado.")

from banco_dados import BancoDados
from sistema_alertas import SistemaAlertas


class ConnectionManager:
    """Gerencia conexões WebSocket."""

    def __init__(self):
        """Inicializa gerenciador."""
        self.active_connections: Set[WebSocket] = set()
        self.user_connections: Dict[str, Set[WebSocket]] = {}

    async def connect(self, websocket: WebSocket, usuario_id: str = None):
        """Conecta um cliente."""
        await websocket.accept()
        self.active_connections.add(websocket)

        if usuario_id:
            if usuario_id not in self.user_connections:
                self.user_connections[usuario_id] = set()
            self.user_connections[usuario_id].add(websocket)

        print(f"✓ Cliente conectado (total: {len(self.active_connections)})")

    def disconnect(self, websocket: WebSocket, usuario_id: str = None):
        """Desconecta um cliente."""
        self.active_connections.discard(websocket)

        if usuario_id and usuario_id in self.user_connections:
            self.user_connections[usuario_id].discard(websocket)

        print(f"✓ Cliente desconectado (total: {len(self.active_connections)})")

    async def broadcast(self, mensagem: Dict[str, Any]):
        """Envia mensagem para todos os clientes."""
        for connection in self.active_connections.copy():
            try:
                await connection.send_json(mensagem)
            except Exception as e:
                print(f"Erro ao enviar para cliente: {e}")
                self.active_connections.discard(connection)

    async def send_to_user(self, usuario_id: str, mensagem: Dict[str, Any]):
        """Envia mensagem para usuário específico."""
        if usuario_id not in self.user_connections:
            return

        for connection in self.user_connections[usuario_id].copy():
            try:
                await connection.send_json(mensagem)
            except Exception as e:
                print(f"Erro ao enviar para usuário: {e}")
                self.user_connections[usuario_id].discard(connection)


class RealtimeUpdater:
    """Atualiza dados em tempo real."""

    def __init__(self, manager: ConnectionManager, db: BancoDados = None):
        """
        Args:
            manager: ConnectionManager
            db: Instância de BancoDados
        """
        self.manager = manager
        self.db = db or BancoDados()
        self.atualizando = False
        self.intervalo_segundos = 5

    async def iniciar_atualizacoes(self):
        """Inicia atualizações periódicas."""
        self.atualizando = True

        while self.atualizando:
            try:
                await self._enviar_atualizacoes()
                await asyncio.sleep(self.intervalo_segundos)
            except Exception as e:
                print(f"Erro ao atualizar: {e}")
                await asyncio.sleep(1)

    async def parar(self):
        """Para atualizações."""
        self.atualizando = False

    async def _enviar_atualizacoes(self):
        """Envia atualizações para clientes."""
        # Obter estatísticas
        stats = self.db.obter_estatisticas()

        mensagem = {
            "tipo": "atualizacao_dashboard",
            "timestamp": datetime.now().isoformat(),
            "dados": {
                "total_modelos": stats['total_modelos'],
                "total_impressoes": stats['total_impressoes'],
                "impressoes_concluidas": stats['impressoes_concluidas'],
                "tempo_total_horas": stats['tempo_impressao_total_horas']
            }
        }

        await self.manager.broadcast(mensagem)

    async def notificar_novo_modelo(self, modelo: Dict[str, Any]):
        """Notifica novo modelo."""
        mensagem = {
            "tipo": "novo_modelo",
            "timestamp": datetime.now().isoformat(),
            "dados": modelo
        }

        await self.manager.broadcast(mensagem)

    async def notificar_impressao_concluida(self, impressao_id: int, tempo_horas: float):
        """Notifica impressão concluída."""
        mensagem = {
            "tipo": "impressao_concluida",
            "timestamp": datetime.now().isoformat(),
            "dados": {
                "impressao_id": impressao_id,
                "tempo_horas": tempo_horas
            }
        }

        await self.manager.broadcast(mensagem)

    async def notificar_alerta(self, alerta: Dict[str, Any]):
        """Notifica alerta."""
        mensagem = {
            "tipo": "novo_alerta",
            "timestamp": datetime.now().isoformat(),
            "dados": alerta,
            "severidade": alerta.get('severidade')
        }

        await self.manager.broadcast(mensagem)


class StreamHandler:
    """Handler para streams de dados."""

    def __init__(self, manager: ConnectionManager):
        """
        Args:
            manager: ConnectionManager
        """
        self.manager = manager

    async def handle_client(self, websocket: WebSocket, usuario_id: str = None):
        """Gerencia conexão de cliente."""
        await self.manager.connect(websocket, usuario_id)

        try:
            while True:
                # Receber mensagem do cliente
                data = await websocket.receive_text()
                mensagem = json.loads(data)

                # Processar mensagem
                await self._processar_mensagem(websocket, mensagem, usuario_id)

        except WebSocketDisconnect:
            self.manager.disconnect(websocket, usuario_id)
        except Exception as e:
            print(f"Erro: {e}")
            self.manager.disconnect(websocket, usuario_id)

    async def _processar_mensagem(self, websocket: WebSocket,
                                  mensagem: Dict[str, Any],
                                  usuario_id: str):
        """Processa mensagem recebida."""
        tipo = mensagem.get('tipo')

        if tipo == 'ping':
            # Heartbeat
            await websocket.send_json({'tipo': 'pong', 'timestamp': datetime.now().isoformat()})

        elif tipo == 'subscribe':
            # Subscribe a atualizações
            canal = mensagem.get('canal')
            await websocket.send_json({
                'tipo': 'subscribed',
                'canal': canal,
                'mensagem': f'Inscrito em {canal}'
            })

        elif tipo == 'unsubscribe':
            # Unsubscribe
            canal = mensagem.get('canal')
            await websocket.send_json({
                'tipo': 'unsubscribed',
                'canal': canal
            })


class RealtimeDashboard:
    """Dashboard em tempo real com WebSocket."""

    def __init__(self, app: FastAPI, db: BancoDados = None):
        """
        Args:
            app: Aplicação FastAPI
            db: Instância de BancoDados
        """
        self.app = app
        self.db = db or BancoDados()
        self.manager = ConnectionManager()
        self.updater = RealtimeUpdater(self.manager, self.db)
        self.handler = StreamHandler(self.manager)

        self._registrar_rotas()

    def _registrar_rotas(self):
        """Registra rotas WebSocket."""

        @self.app.websocket("/ws/dashboard")
        async def websocket_dashboard(websocket: WebSocket):
            """WebSocket para dashboard."""
            await self.handler.handle_client(websocket)

        @self.app.websocket("/ws/alertas")
        async def websocket_alertas(websocket: WebSocket, usuario_id: str = None):
            """WebSocket para alertas."""
            await self.handler.handle_client(websocket, usuario_id)

        @self.app.websocket("/ws/impressoes")
        async def websocket_impressoes(websocket: WebSocket):
            """WebSocket para impressões."""
            await self.handler.handle_client(websocket)

        @self.app.get("/ws/status")
        async def ws_status():
            """Status das conexões WebSocket."""
            return {
                "conexoes_ativas": len(self.manager.active_connections),
                "usuarios": len(self.manager.user_connections),
                "atualizando": self.updater.atualizando
            }

    async def iniciar(self):
        """Inicia atualizações em tempo real."""
        asyncio.create_task(self.updater.iniciar_atualizacoes())
        print("✓ Dashboard em tempo real iniciado")

    async def parar(self):
        """Para atualizações."""
        await self.updater.parar()
        print("✓ Dashboard em tempo real parado")


# ============================================================================
# CLIENTE WEBSOCKET DE TESTE
# ============================================================================

class WebSocketClient:
    """Cliente WebSocket para testes."""

    def __init__(self, url: str = "ws://localhost:8000/ws/dashboard"):
        """
        Args:
            url: URL do WebSocket
        """
        self.url = url
        self.websocket = None
        self.conectado = False

    async def conectar(self):
        """Conecta ao WebSocket."""
        try:
            import websockets

            self.websocket = await websockets.connect(self.url)
            self.conectado = True
            print(f"✓ Conectado a {self.url}")
            return True
        except Exception as e:
            print(f"Erro ao conectar: {e}")
            return False

    async def receber_mensagens(self):
        """Recebe mensagens do servidor."""
        try:
            while self.conectado:
                mensagem = await self.websocket.recv()
                dados = json.loads(mensagem)

                print(f"\n📨 Mensagem recebida:")
                print(f"   Tipo: {dados.get('tipo')}")
                print(f"   Timestamp: {dados.get('timestamp')}")

                if 'dados' in dados:
                    print(f"   Dados: {dados['dados']}")
        except Exception as e:
            print(f"Erro ao receber: {e}")
            self.conectado = False

    async def enviar_ping(self):
        """Envia ping para manter conexão viva."""
        while self.conectado:
            try:
                await self.websocket.send(json.dumps({'tipo': 'ping'}))
                await asyncio.sleep(30)
            except Exception as e:
                print(f"Erro ao enviar ping: {e}")
                self.conectado = False

    async def desconectar(self):
        """Desconecta."""
        if self.websocket:
            await self.websocket.close()
        self.conectado = False
        print("✓ Desconectado")


async def exemplo_cliente_websocket():
    """Exemplo de uso do cliente WebSocket."""

    print("\n" + "="*70)
    print("TESTE - CLIENTE WEBSOCKET")
    print("="*70)

    cliente = WebSocketClient()

    if await cliente.conectar():
        # Executar recebimento e ping em paralelo
        try:
            await asyncio.gather(
                cliente.receber_mensagens(),
                cliente.enviar_ping()
            )
        except KeyboardInterrupt:
            print("\n⏹️ Interrompido")
        finally:
            await cliente.desconectar()

    print("="*70 + "\n")


if __name__ == "__main__":
    # Testar cliente WebSocket
    try:
        asyncio.run(exemplo_cliente_websocket())
    except Exception as e:
        print(f"Erro: {e}")
