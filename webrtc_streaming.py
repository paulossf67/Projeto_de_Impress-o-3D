"""
WebRTC Video Streaming - Monitoramento em tempo real

Funcionalidades:
- Câmera ao vivo via WebRTC
- Monitoramento em tempo real
- Gravação de impressões
- Análise de vídeo
- Transmissão múltipla
"""

from typing import Dict, Any, List, Optional, Callable
from datetime import datetime, timedelta
from enum import Enum
from dataclasses import dataclass
from collections import deque

from logging_config import logger_app


class StreamStatus(str, Enum):
    """Status do stream."""
    CONECTANDO = "conectando"
    ATIVO = "ativo"
    PAUSADO = "pausado"
    DESCONECTADO = "desconectado"
    ERRO = "erro"


@dataclass
class StreamStats:
    """Estatísticas de stream."""
    fps: float
    bitrate_kbps: float
    latencia_ms: float
    pacotes_perdidos: int
    qualidade_video: str  # low, medium, high, ultra
    conexao_tipo: str  # webrtc, rtmp, hls

    def to_dict(self) -> dict:
        """Converte para dicionário."""
        return {
            "fps": self.fps,
            "bitrate_kbps": self.bitrate_kbps,
            "latencia_ms": self.latencia_ms,
            "pacotes_perdidos": self.pacotes_perdidos,
            "qualidade_video": self.qualidade_video,
            "conexao_tipo": self.conexao_tipo
        }


class StreamCamera:
    """Gerenciador de câmera de stream."""

    def __init__(
        self,
        camera_id: int,
        impressora_id: int,
        resolucao: tuple = (1920, 1080),
        fps: int = 30
    ):
        self.camera_id = camera_id
        self.impressora_id = impressora_id
        self.resolucao = resolucao
        self.fps = fps
        self.ativa = False
        self.criada_em = datetime.now()
        self.ultimo_frame = None
        self.listeners: List[Callable] = []

    def ativar(self) -> bool:
        """Ativa câmera."""
        self.ativa = True
        logger_app.info(
            f"Câmera ativada",
            extra={
                "camera_id": self.camera_id,
                "impressora_id": self.impressora_id,
                "resolucao": self.resolucao
            }
        )
        return True

    def desativar(self) -> bool:
        """Desativa câmera."""
        self.ativa = False
        logger_app.info(f"Câmera desativada: {self.camera_id}")
        return True

    def capturar_frame(self) -> Optional[bytes]:
        """Captura frame da câmera."""
        if not self.ativa:
            return None

        # Simulação de frame capturado
        frame_data = {
            "timestamp": datetime.now().isoformat(),
            "camera_id": self.camera_id,
            "resolucao": self.resolucao,
            "tamanho_mb": (self.resolucao[0] * self.resolucao[1] * 3) / (1024 * 1024)
        }

        self.ultimo_frame = frame_data

        # Notifica listeners
        for listener in self.listeners:
            listener(frame_data)

        return str(frame_data).encode()

    def registrar_listener(self, callback: Callable):
        """Registra listener de frames."""
        self.listeners.append(callback)

    def obter_info(self) -> Dict[str, Any]:
        """Obtém informações da câmera."""
        return {
            "camera_id": self.camera_id,
            "impressora_id": self.impressora_id,
            "ativa": self.ativa,
            "resolucao": self.resolucao,
            "fps": self.fps,
            "criada_em": self.criada_em.isoformat(),
            "ultimo_frame": self.ultimo_frame
        }


class WebRTCPeer:
    """Peer de conexão WebRTC."""

    def __init__(self, peer_id: str, camera: StreamCamera):
        self.peer_id = peer_id
        self.camera = camera
        self.status = StreamStatus.CONECTANDO
        self.criado_em = datetime.now()
        self.stats = StreamStats(
            fps=30.0,
            bitrate_kbps=5000,
            latencia_ms=50,
            pacotes_perdidos=0,
            qualidade_video="high",
            conexao_tipo="webrtc"
        )

    def conectar(self) -> bool:
        """Conecta peer ao stream."""
        self.status = StreamStatus.ATIVO
        logger_app.info(
            f"Peer conectado ao stream",
            extra={"peer_id": self.peer_id, "camera_id": self.camera.camera_id}
        )
        return True

    def desconectar(self) -> bool:
        """Desconecta peer."""
        self.status = StreamStatus.DESCONECTADO
        logger_app.info(f"Peer desconectado: {self.peer_id}")
        return True

    def atualizar_stats(self, stats: StreamStats):
        """Atualiza estatísticas."""
        self.stats = stats

    def obter_info(self) -> Dict[str, Any]:
        """Obtém informações do peer."""
        return {
            "peer_id": self.peer_id,
            "status": self.status.value,
            "criado_em": self.criado_em.isoformat(),
            "tempo_conexao": (datetime.now() - self.criado_em).total_seconds(),
            "stats": self.stats.to_dict()
        }


class StreamManager:
    """Gerenciador de streams WebRTC."""

    def __init__(self):
        self.cameras: Dict[int, StreamCamera] = {}
        self.peers: Dict[str, WebRTCPeer] = {}
        self.gravacoes: Dict[int, Dict[str, Any]] = {}
        self.historico_frames = deque(maxlen=300)  # Últimos 10s em 30fps

    def criar_camera(
        self,
        camera_id: int,
        impressora_id: int
    ) -> StreamCamera:
        """Cria nova câmera de stream."""
        camera = StreamCamera(camera_id, impressora_id)
        self.cameras[camera_id] = camera

        logger_app.info(
            "Nova câmera criada",
            extra={"camera_id": camera_id, "impressora_id": impressora_id}
        )

        return camera

    def ativar_stream(self, camera_id: int) -> bool:
        """Ativa stream de câmera."""
        if camera_id not in self.cameras:
            return False

        camera = self.cameras[camera_id]
        success = camera.ativar()

        if success:
            # Inicia captura de frames
            camera.registrar_listener(self._frame_callback)

        return success

    def desativar_stream(self, camera_id: int) -> bool:
        """Desativa stream."""
        if camera_id not in self.cameras:
            return False

        return self.cameras[camera_id].desativar()

    def conectar_peer(self, peer_id: str, camera_id: int) -> bool:
        """Conecta peer ao stream."""
        if camera_id not in self.cameras:
            return False

        camera = self.cameras[camera_id]
        peer = WebRTCPeer(peer_id, camera)
        peer.conectar()

        self.peers[peer_id] = peer

        logger_app.info(
            "Peer conectado",
            extra={"peer_id": peer_id, "total_peers": len(self.peers)}
        )

        return True

    def desconectar_peer(self, peer_id: str) -> bool:
        """Desconecta peer."""
        if peer_id not in self.peers:
            return False

        peer = self.peers[peer_id]
        peer.desconectar()
        del self.peers[peer_id]

        logger_app.info(
            "Peer desconectado",
            extra={"peer_id": peer_id, "total_peers": len(self.peers)}
        )

        return True

    def iniciar_gravacao(
        self,
        camera_id: int,
        impressao_id: int
    ) -> Dict[str, Any]:
        """Inicia gravação de stream."""
        if camera_id not in self.cameras:
            return {"status": "erro", "mensagem": "Câmera não encontrada"}

        gravacao = {
            "gravacao_id": f"REC-{camera_id}-{impressao_id}",
            "camera_id": camera_id,
            "impressao_id": impressao_id,
            "inicio": datetime.now().isoformat(),
            "fim": None,
            "duracao_segundos": 0,
            "tamanho_mb": 0,
            "fps": 30,
            "resolucao": self.cameras[camera_id].resolucao,
            "status": "gravando"
        }

        self.gravacoes[camera_id] = gravacao

        logger_app.info(
            "Gravação iniciada",
            extra={
                "gravacao_id": gravacao["gravacao_id"],
                "impressao_id": impressao_id
            }
        )

        return gravacao

    def finalizar_gravacao(self, camera_id: int) -> Optional[Dict[str, Any]]:
        """Finaliza gravação."""
        if camera_id not in self.gravacoes:
            return None

        gravacao = self.gravacoes[camera_id]
        inicio = datetime.fromisoformat(gravacao["inicio"])
        fim = datetime.now()

        gravacao["fim"] = fim.isoformat()
        gravacao["duracao_segundos"] = (fim - inicio).total_seconds()
        gravacao["tamanho_mb"] = gravacao["duracao_segundos"] * 0.5  # ~500KB/s
        gravacao["status"] = "concluída"

        logger_app.info(
            "Gravação finalizada",
            extra={
                "gravacao_id": gravacao["gravacao_id"],
                "duracao": gravacao["duracao_segundos"]
            }
        )

        return gravacao

    def obter_gravacao(self, gravacao_id: str) -> Optional[Dict[str, Any]]:
        """Obtém informações de gravação."""
        for cam_id, gravacao in self.gravacoes.items():
            if gravacao["gravacao_id"] == gravacao_id:
                return gravacao

        return None

    def obter_stats_stream(self, camera_id: int) -> Optional[Dict[str, Any]]:
        """Obtém estatísticas do stream."""
        if camera_id not in self.cameras:
            return None

        camera = self.cameras[camera_id]
        peers_conectados = [
            p for p in self.peers.values()
            if p.camera.camera_id == camera_id
        ]

        return {
            "camera_id": camera_id,
            "ativa": camera.ativa,
            "peers_conectados": len(peers_conectados),
            "fps": camera.fps,
            "resolucao": camera.resolucao,
            "bitrate_total_kbps": camera.fps * camera.resolucao[0] * camera.resolucao[1] * 3 * 8 / 1000,
            "peers": [p.obter_info() for p in peers_conectados]
        }

    def _frame_callback(self, frame: Dict[str, Any]):
        """Callback de novo frame."""
        self.historico_frames.append(frame)

    def obter_historico(self, camera_id: int, segundos: int = 10) -> List:
        """Obtém histórico de frames."""
        # Filtra frames dos últimos N segundos
        agora = datetime.now()
        limite = agora - timedelta(seconds=segundos)

        frames = [
            f for f in self.historico_frames
            if datetime.fromisoformat(f["timestamp"]) > limite
        ]

        return frames


class StreamAnalyzer:
    """Analisador de vídeo de stream."""

    def __init__(self):
        self.deteccoes: List[Dict[str, Any]] = []

    def analisar_frame(self, frame: Dict[str, Any]) -> Dict[str, Any]:
        """Analisa frame para detecções."""

        analise = {
            "timestamp": datetime.now().isoformat(),
            "frame_info": frame,
            "deteccoes": {
                "objetos": [],
                "anomalias": [],
                "alertas": []
            },
            "confianca": 0.95
        }

        # Simulação de detecções
        # Em produção: usar OpenCV/TensorFlow para análise real

        self.deteccoes.append(analise)

        return analise

    def obter_relatorio(self) -> Dict[str, Any]:
        """Obtém relatório de análise."""
        total_frames = len(self.deteccoes)
        frames_com_alerta = sum(
            1 for d in self.deteccoes
            if d["deteccoes"]["alertas"]
        )

        return {
            "total_frames_analisados": total_frames,
            "frames_com_alerta": frames_com_alerta,
            "taxa_alerta": (frames_com_alerta / total_frames * 100) if total_frames > 0 else 0,
            "timestamp_analise": datetime.now().isoformat()
        }


if __name__ == "__main__":
    print("\n" + "="*70)
    print("WEBRTC VIDEO STREAMING - TESTE")
    print("="*70)

    # Teste Stream Manager
    print("\n1. Stream Manager:")
    manager = StreamManager()

    # Cria câmera
    camera = manager.criar_camera(camera_id=1, impressora_id=1)
    print(f"   Câmera criada: {camera.camera_id}")

    # Ativa stream
    manager.ativar_stream(1)
    print("   Stream ativado")

    # Conecta peer
    manager.conectar_peer("peer-001", camera_id=1)
    print("   Peer conectado")

    # Inicia gravação
    gravacao = manager.iniciar_gravacao(camera_id=1, impressao_id=100)
    print(f"   Gravação iniciada: {gravacao['gravacao_id']}")

    # Captura frames
    for _ in range(3):
        camera.capturar_frame()
    print("   Frames capturados")

    # Finaliza gravação
    gravacao_final = manager.finalizar_gravacao(1)
    print(f"   Gravação finalizada: {gravacao_final['duracao_segundos']:.1f}s")

    # Obtém stats
    print("\n2. Estatísticas:")
    stats = manager.obter_stats_stream(1)
    print(f"   Peers conectados: {stats['peers_conectados']}")
    print(f"   Bitrate: {stats['bitrate_total_kbps']:.0f} kbps")

    # Teste Analyzer
    print("\n3. Stream Analyzer:")
    analyzer = StreamAnalyzer()

    if camera.ultimo_frame:
        analise = analyzer.analisar_frame(camera.ultimo_frame)
        print(f"   Frame analisado: confiança {analise['confianca']*100:.0f}%")

    relatorio = analyzer.obter_relatorio()
    print(f"   Total de frames analisados: {relatorio['total_frames_analisados']}")

    print("\n✓ WebRTC Streaming configurado")
    print("="*70 + "\n")
