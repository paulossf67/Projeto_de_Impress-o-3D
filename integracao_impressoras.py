"""
Integração com Múltiplas Impressoras

Suporte para OctoPrint, Creality, Anycubic, Elegoo, Artillery.
"""

from typing import Optional, Dict, Any, List
from abc import ABC, abstractmethod
import requests
from pathlib import Path


class ImpressoraBase(ABC):
    """Classe base para integração com impressoras."""

    def __init__(self, nome: str, url: str, api_key: str = None):
        """
        Args:
            nome: Nome da impressora
            url: URL da impressora
            api_key: Chave de API (se necessário)
        """
        self.nome = nome
        self.url = url.rstrip('/')
        self.api_key = api_key
        self.conectado = False

    @abstractmethod
    async def conectar(self) -> bool:
        """Conecta à impressora."""
        pass

    @abstractmethod
    async def obter_status(self) -> Dict[str, Any]:
        """Obtém status atual."""
        pass

    @abstractmethod
    async def enviar_arquivo(self, caminho_gcode: str) -> bool:
        """Envia arquivo G-code."""
        pass

    @abstractmethod
    async def iniciar_impressao(self) -> bool:
        """Inicia impressão."""
        pass

    @abstractmethod
    async def pausar(self) -> bool:
        """Pausa impressão."""
        pass

    @abstractmethod
    async def retomar(self) -> bool:
        """Retoma impressão."""
        pass

    @abstractmethod
    async def cancelar(self) -> bool:
        """Cancela impressão."""
        pass


class OctoPrintIntegration(ImpressoraBase):
    """Integração com OctoPrint."""

    async def conectar(self) -> bool:
        """Conecta ao OctoPrint."""
        try:
            headers = {'X-API-Key': self.api_key} if self.api_key else {}
            response = requests.get(f"{self.url}/api/version", headers=headers, timeout=5)
            self.conectado = response.status_code == 200
            return self.conectado
        except Exception as e:
            print(f"Erro ao conectar com OctoPrint: {e}")
            return False

    async def obter_status(self) -> Dict[str, Any]:
        """Obtém status do OctoPrint."""
        try:
            headers = {'X-API-Key': self.api_key}
            response = requests.get(f"{self.url}/api/printer", headers=headers, timeout=5)

            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Erro ao obter status: {e}")

        return {}

    async def enviar_arquivo(self, caminho_gcode: str) -> bool:
        """Envia arquivo para OctoPrint."""
        try:
            headers = {'X-API-Key': self.api_key}

            with open(caminho_gcode, 'rb') as f:
                files = {'file': (Path(caminho_gcode).name, f)}
                response = requests.post(
                    f"{self.url}/api/files/local",
                    headers=headers,
                    files=files,
                    timeout=30
                )

            return response.status_code in [200, 201]
        except Exception as e:
            print(f"Erro ao enviar arquivo: {e}")
            return False

    async def iniciar_impressao(self) -> bool:
        """Inicia impressão no OctoPrint."""
        try:
            headers = {'X-API-Key': self.api_key}
            response = requests.post(
                f"{self.url}/api/job",
                headers=headers,
                json={'command': 'start'},
                timeout=5
            )
            return response.status_code == 204
        except Exception as e:
            print(f"Erro ao iniciar impressão: {e}")
            return False

    async def pausar(self) -> bool:
        """Pausa impressão."""
        try:
            headers = {'X-API-Key': self.api_key}
            response = requests.post(
                f"{self.url}/api/job",
                headers=headers,
                json={'command': 'pause', 'action': 'pause'},
                timeout=5
            )
            return response.status_code == 204
        except Exception as e:
            print(f"Erro ao pausar: {e}")
            return False

    async def retomar(self) -> bool:
        """Retoma impressão."""
        try:
            headers = {'X-API-Key': self.api_key}
            response = requests.post(
                f"{self.url}/api/job",
                headers=headers,
                json={'command': 'pause', 'action': 'resume'},
                timeout=5
            )
            return response.status_code == 204
        except Exception as e:
            print(f"Erro ao retomar: {e}")
            return False

    async def cancelar(self) -> bool:
        """Cancela impressão."""
        try:
            headers = {'X-API-Key': self.api_key}
            response = requests.post(
                f"{self.url}/api/job",
                headers=headers,
                json={'command': 'cancel'},
                timeout=5
            )
            return response.status_code == 204
        except Exception as e:
            print(f"Erro ao cancelar: {e}")
            return False


class CrealityIntegration(ImpressoraBase):
    """Integração com Creality (Ender 3, Ender 5, etc)."""

    async def conectar(self) -> bool:
        """Conecta à Creality."""
        try:
            response = requests.get(f"{self.url}/api/status", timeout=5)
            self.conectado = response.status_code == 200
            return self.conectado
        except Exception as e:
            print(f"Erro ao conectar com Creality: {e}")
            return False

    async def obter_status(self) -> Dict[str, Any]:
        """Obtém status da Creality."""
        try:
            response = requests.get(f"{self.url}/api/status", timeout=5)

            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Erro ao obter status: {e}")

        return {}

    async def enviar_arquivo(self, caminho_gcode: str) -> bool:
        """Envia arquivo para Creality."""
        try:
            with open(caminho_gcode, 'rb') as f:
                files = {'file': (Path(caminho_gcode).name, f)}
                response = requests.post(
                    f"{self.url}/api/upload",
                    files=files,
                    timeout=30
                )

            return response.status_code in [200, 201]
        except Exception as e:
            print(f"Erro ao enviar arquivo: {e}")
            return False

    async def iniciar_impressao(self) -> bool:
        """Inicia impressão na Creality."""
        try:
            response = requests.post(
                f"{self.url}/api/print/start",
                timeout=5
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Erro ao iniciar impressão: {e}")
            return False

    async def pausar(self) -> bool:
        """Pausa impressão."""
        try:
            response = requests.post(f"{self.url}/api/print/pause", timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Erro ao pausar: {e}")
            return False

    async def retomar(self) -> bool:
        """Retoma impressão."""
        try:
            response = requests.post(f"{self.url}/api/print/resume", timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Erro ao retomar: {e}")
            return False

    async def cancelar(self) -> bool:
        """Cancela impressão."""
        try:
            response = requests.post(f"{self.url}/api/print/stop", timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Erro ao cancelar: {e}")
            return False


class AnycubicIntegration(ImpressoraBase):
    """Integração com Anycubic (i3 Mega, Photon, etc)."""

    async def conectar(self) -> bool:
        """Conecta à Anycubic."""
        try:
            response = requests.get(f"{self.url}/api/device", timeout=5)
            self.conectado = response.status_code == 200
            return self.conectado
        except Exception as e:
            print(f"Erro ao conectar com Anycubic: {e}")
            return False

    async def obter_status(self) -> Dict[str, Any]:
        """Obtém status da Anycubic."""
        try:
            response = requests.get(f"{self.url}/api/device", timeout=5)
            if response.status_code == 200:
                return response.json()
        except Exception as e:
            print(f"Erro ao obter status: {e}")

        return {}

    async def enviar_arquivo(self, caminho_gcode: str) -> bool:
        """Envia arquivo para Anycubic."""
        try:
            with open(caminho_gcode, 'rb') as f:
                files = {'file': (Path(caminho_gcode).name, f)}
                response = requests.post(
                    f"{self.url}/api/upload",
                    files=files,
                    timeout=30
                )
            return response.status_code in [200, 201]
        except Exception as e:
            print(f"Erro ao enviar arquivo: {e}")
            return False

    async def iniciar_impressao(self) -> bool:
        """Inicia impressão na Anycubic."""
        try:
            response = requests.post(f"{self.url}/api/print", timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Erro ao iniciar impressão: {e}")
            return False

    async def pausar(self) -> bool:
        """Pausa impressão."""
        try:
            response = requests.post(f"{self.url}/api/print/pause", timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Erro ao pausar: {e}")
            return False

    async def retomar(self) -> bool:
        """Retoma impressão."""
        try:
            response = requests.post(f"{self.url}/api/print/resume", timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Erro ao retomar: {e}")
            return False

    async def cancelar(self) -> bool:
        """Cancela impressão."""
        try:
            response = requests.post(f"{self.url}/api/print/stop", timeout=5)
            return response.status_code == 200
        except Exception as e:
            print(f"Erro ao cancelar: {e}")
            return False


class GerenciadorImpressoras:
    """Gerenciador centralizado de impressoras."""

    def __init__(self):
        """Inicializa gerenciador."""
        self.impressoras: Dict[str, ImpressoraBase] = {}

    def registrar_octoprint(self, nome: str, url: str, api_key: str) -> bool:
        """Registra impressora OctoPrint."""
        try:
            impressora = OctoPrintIntegration(nome, url, api_key)
            self.impressoras[nome] = impressora
            print(f"✓ OctoPrint registrada: {nome}")
            return True
        except Exception as e:
            print(f"Erro ao registrar OctoPrint: {e}")
            return False

    def registrar_creality(self, nome: str, url: str) -> bool:
        """Registra impressora Creality."""
        try:
            impressora = CrealityIntegration(nome, url)
            self.impressoras[nome] = impressora
            print(f"✓ Creality registrada: {nome}")
            return True
        except Exception as e:
            print(f"Erro ao registrar Creality: {e}")
            return False

    def registrar_anycubic(self, nome: str, url: str) -> bool:
        """Registra impressora Anycubic."""
        try:
            impressora = AnycubicIntegration(nome, url)
            self.impressoras[nome] = impressora
            print(f"✓ Anycubic registrada: {nome}")
            return True
        except Exception as e:
            print(f"Erro ao registrar Anycubic: {e}")
            return False

    async def conectar_todas(self) -> Dict[str, bool]:
        """Conecta a todas as impressoras."""
        resultados = {}

        for nome, impressora in self.impressoras.items():
            conectado = await impressora.conectar()
            resultados[nome] = conectado

            status = "✓" if conectado else "✗"
            print(f"{status} {nome}: {conectado}")

        return resultados

    async def obter_status_todas(self) -> Dict[str, Dict[str, Any]]:
        """Obtém status de todas as impressoras."""
        status = {}

        for nome, impressora in self.impressoras.items():
            if impressora.conectado:
                status[nome] = await impressora.obter_status()
            else:
                status[nome] = {"conectado": False}

        return status

    def listar_impressoras(self) -> List[str]:
        """Lista todas as impressoras registradas."""
        return list(self.impressoras.keys())

    def obter_impressora(self, nome: str) -> Optional[ImpressoraBase]:
        """Obtém impressora por nome."""
        return self.impressoras.get(nome)
