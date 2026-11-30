"""
Cliente OctoPrint - Integração com impressora

Permite enviar arquivos G-code e monitorar impressão em tempo real.
"""

import requests
import json
from pathlib import Path
from typing import Dict, Optional, Any


class OctoPrintClient:
    """Cliente para integração com OctoPrint."""

    def __init__(self, url: str, api_key: str):
        """
        Args:
            url: URL do OctoPrint (ex: http://raspberry-ip:5000)
            api_key: Chave de API do OctoPrint
        """
        self.url = url.rstrip('/')
        self.api_key = api_key
        self.headers = {'X-API-Key': api_key}

    def conectado(self) -> bool:
        """Verifica se está conectado ao OctoPrint."""
        try:
            resp = requests.get(f"{self.url}/api/version", headers=self.headers, timeout=5)
            return resp.status_code == 200
        except:
            return False

    def obter_info(self) -> Optional[Dict[str, Any]]:
        """Obtém informações da impressora."""
        try:
            resp = requests.get(f"{self.url}/api/printer", headers=self.headers, timeout=5)
            if resp.status_code == 200:
                return resp.json()
        except:
            pass
        return None

    def obter_progresso(self) -> Optional[Dict[str, Any]]:
        """Obtém progresso da impressão atual."""
        try:
            resp = requests.get(f"{self.url}/api/job", headers=self.headers, timeout=5)
            if resp.status_code == 200:
                return resp.json()
        except:
            pass
        return None

    def enviar_arquivo(self, caminho_gcode: str, selecionar=False, imprimir=False) -> bool:
        """
        Envia arquivo G-code para OctoPrint.

        Args:
            caminho_gcode: Caminho do arquivo .gcode
            selecionar: Se True, seleciona o arquivo
            imprimir: Se True, inicia impressão automaticamente

        Returns:
            True se sucesso
        """
        try:
            path = Path(caminho_gcode)

            with open(path, 'rb') as f:
                files = {'file': (path.name, f)}
                data = {
                    'select': 'true' if selecionar else 'false',
                    'print': 'true' if imprimir else 'false'
                }

                resp = requests.post(
                    f"{self.url}/api/files/local",
                    headers=self.headers,
                    files=files,
                    data=data,
                    timeout=30
                )

                return resp.status_code in [200, 201]
        except:
            return False

    def iniciar_impressao(self) -> bool:
        """Inicia impressão do arquivo selecionado."""
        try:
            data = {'command': 'start'}
            resp = requests.post(
                f"{self.url}/api/job",
                headers=self.headers,
                json=data,
                timeout=5
            )
            return resp.status_code == 204
        except:
            return False

    def pausar(self) -> bool:
        """Pausa impressão."""
        try:
            data = {'command': 'pause', 'action': 'pause'}
            resp = requests.post(
                f"{self.url}/api/job",
                headers=self.headers,
                json=data,
                timeout=5
            )
            return resp.status_code == 204
        except:
            return False

    def retomar(self) -> bool:
        """Retoma impressão pausada."""
        try:
            data = {'command': 'pause', 'action': 'resume'}
            resp = requests.post(
                f"{self.url}/api/job",
                headers=self.headers,
                json=data,
                timeout=5
            )
            return resp.status_code == 204
        except:
            return False

    def cancelar(self) -> bool:
        """Cancela impressão."""
        try:
            data = {'command': 'cancel'}
            resp = requests.post(
                f"{self.url}/api/job",
                headers=self.headers,
                json=data,
                timeout=5
            )
            return resp.status_code == 204
        except:
            return False

    def listar_arquivos(self) -> list:
        """Lista arquivos G-code salvos no OctoPrint."""
        try:
            resp = requests.get(
                f"{self.url}/api/files/local",
                headers=self.headers,
                timeout=5
            )
            if resp.status_code == 200:
                data = resp.json()
                return data.get('files', [])
        except:
            pass
        return []
