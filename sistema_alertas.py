"""
Sistema de Alertas - Monitoramento de impressoras e eventos

Detecta problemas e envia notificações.
"""

import threading
import time
from datetime import datetime
from typing import Callable, List, Dict, Any, Optional
from pathlib import Path
import json
from banco_dados import BancoDados
from octoprint_client import OctoPrintClient


class Alerta:
    """Representa um alerta."""

    def __init__(self, tipo: str, severidade: str, mensagem: str,
                 timestamp: datetime = None, dados: Dict = None):
        """
        Args:
            tipo: Tipo do alerta (offline, erro, aviso, info)
            severidade: Severidade (critica, alta, media, baixa)
            mensagem: Mensagem do alerta
            timestamp: Data/hora do alerta
            dados: Dados adicionais
        """
        self.tipo = tipo
        self.severidade = severidade
        self.mensagem = mensagem
        self.timestamp = timestamp or datetime.now()
        self.dados = dados or {}
        self.lido = False

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "tipo": self.tipo,
            "severidade": self.severidade,
            "mensagem": self.mensagem,
            "timestamp": self.timestamp.isoformat(),
            "dados": self.dados,
            "lido": self.lido
        }


class SistemaAlertas:
    """Gerenciador de alertas e monitoramento."""

    def __init__(self, banco_dados: BancoDados = None):
        """
        Args:
            banco_dados: Instância de BancoDados
        """
        self.db = banco_dados or BancoDados()
        self.alertas: List[Alerta] = []
        self.callbacks: Dict[str, List[Callable]] = {}
        self.monitorando = False
        self.thread_monitor = None
        self.octoprint_configs: Dict[str, Dict] = {}

        self._carregar_configuracoes()

    def _carregar_configuracoes(self):
        """Carrega configurações salvas."""
        config = self.db.obter_configuracao("octoprint_impressoras")
        if config:
            self.octoprint_configs = config

    def registrar_callback(self, tipo_alerta: str, funcao: Callable):
        """
        Registra callback para tipo de alerta.

        Args:
            tipo_alerta: Tipo do alerta
            funcao: Função a chamar quando alerta ocorre
        """
        if tipo_alerta not in self.callbacks:
            self.callbacks[tipo_alerta] = []

        self.callbacks[tipo_alerta].append(funcao)

    def gerar_alerta(self, tipo: str, severidade: str, mensagem: str,
                    dados: Dict = None):
        """Gera novo alerta."""
        alerta = Alerta(tipo, severidade, mensagem, dados=dados)
        self.alertas.append(alerta)

        # Executar callbacks registrados
        if tipo in self.callbacks:
            for callback in self.callbacks[tipo]:
                try:
                    callback(alerta)
                except Exception as e:
                    print(f"Erro ao executar callback: {e}")

    def obter_alertas(self, nao_lidos_apenas: bool = False,
                     limite: int = 50) -> List[Dict]:
        """Obtém lista de alertas."""
        alertas = self.alertas if not nao_lidos_apenas else [a for a in self.alertas if not a.lido]

        return [a.to_dict() for a in alertas[-limite:]]

    def marcar_lido(self, indice: int):
        """Marca alerta como lido."""
        if 0 <= indice < len(self.alertas):
            self.alertas[indice].lido = True

    def limpar_alertas_antigos(self, dias: int = 7):
        """Remove alertas mais antigos que N dias."""
        agora = datetime.now()
        self.alertas = [
            a for a in self.alertas
            if (agora - a.timestamp).days < dias
        ]

    def adicionar_impressora_octoprint(self, nome: str, url: str, api_key: str):
        """Adiciona impressora OctoPrint para monitoramento."""
        self.octoprint_configs[nome] = {
            "url": url,
            "api_key": api_key,
            "ultima_verificacao": None,
            "status": "desconhecido"
        }

        self.db.salvar_configuracao("octoprint_impressoras", self.octoprint_configs)

    def iniciar_monitoramento(self, intervalo_segundos: int = 60):
        """Inicia thread de monitoramento."""
        if self.monitorando:
            return

        self.monitorando = True
        self.thread_monitor = threading.Thread(
            target=self._thread_monitoramento,
            args=(intervalo_segundos,),
            daemon=True
        )
        self.thread_monitor.start()

    def parar_monitoramento(self):
        """Para monitoramento."""
        self.monitorando = False
        if self.thread_monitor:
            self.thread_monitor.join(timeout=5)

    def _thread_monitoramento(self, intervalo: int):
        """Thread de monitoramento (executa em background)."""
        while self.monitorando:
            try:
                self._verificar_impressoras()
                time.sleep(intervalo)
            except Exception as e:
                self.gerar_alerta(
                    "erro",
                    "alta",
                    f"Erro no monitoramento: {e}"
                )
                time.sleep(intervalo)

    def _verificar_impressoras(self):
        """Verifica status de todas as impressoras OctoPrint."""
        for nome, config in self.octoprint_configs.items():
            try:
                client = OctoPrintClient(config["url"], config["api_key"])

                if client.conectado():
                    info = client.obter_info()

                    if config["status"] == "offline":
                        self.gerar_alerta(
                            "impressora_online",
                            "media",
                            f"Impressora '{nome}' está online novamente"
                        )

                    config["status"] = "online"

                    # Verificar temperatura
                    if info and "state" in info:
                        self._verificar_temperatura(nome, info)

                else:
                    if config["status"] != "offline":
                        self.gerar_alerta(
                            "impressora_offline",
                            "critica",
                            f"Impressora '{nome}' está OFFLINE!",
                            dados={"impressora": nome}
                        )

                    config["status"] = "offline"

                config["ultima_verificacao"] = datetime.now().isoformat()

            except Exception as e:
                self.gerar_alerta(
                    "erro_conexao",
                    "alta",
                    f"Erro ao conectar com '{nome}': {e}",
                    dados={"impressora": nome}
                )
                config["status"] = "erro"

    def _verificar_temperatura(self, nome_impressora: str, info: Dict):
        """Verifica temperaturas da impressora."""
        try:
            if "state" in info:
                estado = info["state"]

                if "temperatures" in estado:
                    temps = estado["temperatures"]

                    # Verificar hotend
                    if "tool0" in temps:
                        temp_atual = temps["tool0"].get("actual", 0)
                        temp_target = temps["tool0"].get("target", 0)

                        if temp_target > 0 and temp_atual < temp_target * 0.8:
                            self.gerar_alerta(
                                "temperatura_baixa",
                                "media",
                                f"Hotend de '{nome_impressora}' está abaixo do alvo: "
                                f"{temp_atual:.0f}°C (alvo: {temp_target:.0f}°C)",
                                dados={
                                    "impressora": nome_impressora,
                                    "temperatura_atual": temp_atual,
                                    "temperatura_alvo": temp_target
                                }
                            )

                    # Verificar bed
                    if "bed" in temps:
                        temp_atual = temps["bed"].get("actual", 0)
                        temp_target = temps["bed"].get("target", 0)

                        if temp_target > 0 and temp_atual < temp_target * 0.8:
                            self.gerar_alerta(
                                "cama_temperatura_baixa",
                                "media",
                                f"Cama de '{nome_impressora}' está abaixo do alvo: "
                                f"{temp_atual:.0f}°C (alvo: {temp_target:.0f}°C)"
                            )

        except Exception as e:
            print(f"Erro ao verificar temperatura: {e}")

    def gerar_relatorio_alertas(self, caminho_arquivo: str = None) -> str:
        """Gera relatório de alertas."""
        if caminho_arquivo is None:
            caminho_arquivo = f"saidas/relatorio_alertas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

        relatorio = []
        relatorio.append("="*70)
        relatorio.append("RELATÓRIO DE ALERTAS")
        relatorio.append(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
        relatorio.append("="*70)
        relatorio.append("")

        # Resumo
        total = len(self.alertas)
        criticas = len([a for a in self.alertas if a.severidade == "critica"])
        altas = len([a for a in self.alertas if a.severidade == "alta"])

        relatorio.append(f"Total de alertas: {total}")
        relatorio.append(f"  - Críticos: {criticas}")
        relatorio.append(f"  - Altos: {altas}")
        relatorio.append("")

        # Alertas por tipo
        tipos = {}
        for alerta in self.alertas:
            if alerta.tipo not in tipos:
                tipos[alerta.tipo] = 0
            tipos[alerta.tipo] += 1

        relatorio.append("Alertas por tipo:")
        for tipo, count in sorted(tipos.items(), key=lambda x: x[1], reverse=True):
            relatorio.append(f"  - {tipo}: {count}")
        relatorio.append("")

        # Detalhes dos últimos alertas
        relatorio.append("Últimos 10 alertas:")
        relatorio.append("-"*70)

        for alerta in self.alertas[-10:]:
            relatorio.append(f"[{alerta.timestamp.strftime('%H:%M:%S')}] "
                           f"[{alerta.severidade.upper()}] {alerta.tipo}")
            relatorio.append(f"  {alerta.mensagem}")
            if alerta.dados:
                relatorio.append(f"  Dados: {alerta.dados}")
            relatorio.append("")

        relatorio.append("="*70)

        conteudo = "\n".join(relatorio)

        Path(caminho_arquivo).parent.mkdir(parents=True, exist_ok=True)

        with open(caminho_arquivo, 'w', encoding='utf-8') as f:
            f.write(conteudo)

        return caminho_arquivo

    def exportar_alertas_json(self, caminho_arquivo: str = None) -> str:
        """Exporta alertas em JSON."""
        if caminho_arquivo is None:
            caminho_arquivo = f"saidas/alertas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        dados = {
            "data_exportacao": datetime.now().isoformat(),
            "total_alertas": len(self.alertas),
            "alertas": [a.to_dict() for a in self.alertas]
        }

        Path(caminho_arquivo).parent.mkdir(parents=True, exist_ok=True)

        with open(caminho_arquivo, 'w', encoding='utf-8') as f:
            json.dump(dados, f, indent=2, ensure_ascii=False)

        return caminho_arquivo

    def obter_resumo_status(self) -> Dict[str, Any]:
        """Obtém resumo do status geral."""
        return {
            "total_alertas": len(self.alertas),
            "alertas_nao_lidos": len([a for a in self.alertas if not a.lido]),
            "alertas_criticos": len([a for a in self.alertas if a.severidade == "critica"]),
            "impressoras_offline": len([
                c for c in self.octoprint_configs.values()
                if c["status"] == "offline"
            ]),
            "impressoras_online": len([
                c for c in self.octoprint_configs.values()
                if c["status"] == "online"
            ]),
            "monitorando": self.monitorando
        }
