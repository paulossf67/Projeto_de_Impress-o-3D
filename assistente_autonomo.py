"""
Assistente Autônomo para Impressão 3D.

Roda continuamente monitorando requisições e gerando modelos automaticamente.

Uso:
    python assistente_autonomo.py
"""

import os
import sys
import json
import time
import logging
from pathlib import Path
from datetime import datetime, timedelta
from queue import Queue
from threading import Thread

sys.path.insert(0, str(Path(__file__).parent))

from mcp_server import executar_ferramenta
from gerenciador_perfis import GerenciadorPerfis


# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('saidas/assistente_autonomo.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


class FilaRequisicoes:
    """Gerencia fila de requisições para gerar modelos."""

    def __init__(self, arquivo_fila: str = "saidas/fila_requisicoes.json"):
        """
        Inicializa a fila.

        Args:
            arquivo_fila: Caminho do arquivo de fila persistente
        """
        self.arquivo_fila = Path(arquivo_fila)
        self.arquivo_fila.parent.mkdir(exist_ok=True)
        self.requisicoes = []
        self._carregar()

    def adicionar(self, tipo: str, parametros: dict, prioridade: int = 5) -> dict:
        """
        Adiciona uma requisição à fila.

        Args:
            tipo: Tipo de modelo ("engrenagem", "texto", "relevo", etc)
            parametros: Parâmetros para gerar
            prioridade: 1-10 (10 = máxima prioridade)

        Returns:
            Requisição criada
        """

        requisicao = {
            "id": len(self.requisicoes) + 1,
            "tipo": tipo,
            "parametros": parametros,
            "prioridade": prioridade,
            "status": "pendente",
            "data_criacao": datetime.now().isoformat(),
            "data_processamento": None,
            "arquivo_saida": None,
            "erro": None,
        }

        self.requisicoes.append(requisicao)
        self._salvar()

        logger.info(f"Requisição #{requisicao['id']} adicionada: {tipo}")
        return requisicao

    def obter_proxima(self) -> dict:
        """Obtém próxima requisição (maior prioridade primeiro)."""

        pendentes = [r for r in self.requisicoes if r["status"] == "pendente"]

        if not pendentes:
            return None

        # Ordena por prioridade (descendente) e data (ascendente)
        pendentes.sort(key=lambda x: (-x["prioridade"], x["data_criacao"]))

        return pendentes[0]

    def atualizar_status(self, req_id: int, status: str,
                        arquivo: str = None, erro: str = None):
        """Atualiza status de uma requisição."""

        for req in self.requisicoes:
            if req["id"] == req_id:
                req["status"] = status
                req["data_processamento"] = datetime.now().isoformat()
                if arquivo:
                    req["arquivo_saida"] = arquivo
                if erro:
                    req["erro"] = erro
                self._salvar()

                logger.info(f"Requisição #{req_id} → {status}")
                return

    def listar_pendentes(self) -> list:
        """Lista requisições pendentes."""
        return [r for r in self.requisicoes if r["status"] == "pendente"]

    def listar_processadas(self) -> list:
        """Lista requisições processadas."""
        return [r for r in self.requisicoes if r["status"] == "processado"]

    def listar_erros(self) -> list:
        """Lista requisições com erro."""
        return [r for r in self.requisicoes if r["status"] == "erro"]

    def _salvar(self):
        """Salva fila em arquivo."""
        with open(self.arquivo_fila, 'w', encoding='utf-8') as f:
            json.dump(self.requisicoes, f, indent=2, ensure_ascii=False)

    def _carregar(self):
        """Carrega fila do arquivo."""
        if self.arquivo_fila.exists():
            with open(self.arquivo_fila, 'r', encoding='utf-8') as f:
                self.requisicoes = json.load(f)


class AssistenteAutonomo:
    """Assistente autônomo para gerar modelos."""

    def __init__(self, intervalo_verificacao: int = 10):
        """
        Inicializa o assistente.

        Args:
            intervalo_verificacao: Segundos entre verificações de fila
        """
        self.intervalo = intervalo_verificacao
        self.fila = FilaRequisicoes()
        self.gerenciador_perfis = GerenciadorPerfis()
        self.ativo = False
        self.thread_worker = None

        # Mapeamento de tipos para ferramentas
        self.mapa_ferramentas = {
            "engrenagem": "gerar_engrenagem",
            "par_engrenagens": "gerar_par_engrenagens",
            "texto": "gerar_texto_3d",
            "etiqueta": "gerar_etiqueta",
            "relevo": "foto_para_relevo",
        }

    def iniciar(self):
        """Inicia o assistente autônomo."""

        if self.ativo:
            logger.warning("Assistente já está ativo")
            return

        self.ativo = True
        self.thread_worker = Thread(target=self._loop_processamento, daemon=True)
        self.thread_worker.start()

        logger.info("🤖 Assistente Autônomo INICIADO")

    def parar(self):
        """Para o assistente autônomo."""

        self.ativo = False

        if self.thread_worker:
            self.thread_worker.join(timeout=5)

        logger.info("🛑 Assistente Autônomo PARADO")

    def _loop_processamento(self):
        """Loop principal de processamento."""

        while self.ativo:
            try:
                # Obtém próxima requisição
                requisicao = self.fila.obter_proxima()

                if requisicao:
                    logger.info(f"Processando requisição #{requisicao['id']}")
                    self._processar_requisicao(requisicao)

                else:
                    # Nenhuma requisição, aguarda
                    time.sleep(self.intervalo)

            except Exception as e:
                logger.error(f"Erro no loop: {e}")
                time.sleep(self.intervalo)

    def _processar_requisicao(self, requisicao: dict):
        """Processa uma requisição individual."""

        tipo = requisicao["tipo"]
        parametros = requisicao["parametros"]
        req_id = requisicao["id"]

        try:
            # Mapeia tipo para ferramenta
            if tipo not in self.mapa_ferramentas:
                raise ValueError(f"Tipo desconhecido: {tipo}")

            ferramenta = self.mapa_ferramentas[tipo]

            # Adiciona arquivo de saída padrão
            if "arquivo_saida" not in parametros:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                parametros["arquivo_saida"] = f"saidas/automatico_{tipo}_{timestamp}.stl"

            # Executa ferramenta
            logger.info(f"  Executando: {ferramenta}")
            resultado = executar_ferramenta(ferramenta, parametros)

            if resultado.get("sucesso"):
                arquivo = resultado.get("arquivo", parametros.get("arquivo_saida"))
                self.fila.atualizar_status(req_id, "processado", arquivo=arquivo)
                logger.info(f"  ✅ Sucesso: {arquivo}")

                # Registra no gerenciador
                self.gerenciador_perfis.registrar_modelo(
                    f"auto_{req_id}",
                    tipo,
                    parametros,
                    tamanho_mb=0.0
                )

            else:
                erro = resultado.get("erro", "Erro desconhecido")
                self.fila.atualizar_status(req_id, "erro", erro=erro)
                logger.error(f"  ❌ Erro: {erro}")

        except Exception as e:
            self.fila.atualizar_status(req_id, "erro", erro=str(e))
            logger.error(f"Erro ao processar: {e}")

    def adicionar_requisicao(self, tipo: str, parametros: dict,
                            prioridade: int = 5) -> dict:
        """Adiciona uma requisição."""
        return self.fila.adicionar(tipo, parametros, prioridade)

    def status(self) -> dict:
        """Retorna status atual do assistente."""

        pendentes = self.fila.listar_pendentes()
        processadas = self.fila.listar_processadas()
        erros = self.fila.listar_erros()

        return {
            "ativo": self.ativo,
            "pendentes": len(pendentes),
            "processadas": len(processadas),
            "erros": len(erros),
            "total": len(self.fila.requisicoes),
        }

    def listar_fila(self) -> dict:
        """Lista toda a fila."""

        return {
            "pendentes": self.fila.listar_pendentes(),
            "processadas": self.fila.listar_processadas(),
            "erros": self.fila.listar_erros(),
        }


class MonitorSistema:
    """Monitora saúde do sistema."""

    def __init__(self, assistente: AssistenteAutonomo):
        self.assistente = assistente
        self.tempo_inicio = datetime.now()

    def relatorio(self) -> dict:
        """Gera relatório de sistema."""

        status = self.assistente.status()
        tempo_execucao = datetime.now() - self.tempo_inicio

        return {
            "timestamp": datetime.now().isoformat(),
            "tempo_execucao_minutos": tempo_execucao.total_seconds() / 60,
            "status": status,
            "velocidade_processamento": status["processadas"] / max(1, tempo_execucao.total_seconds() / 60),
        }


def exemplo_cli():
    """Interface CLI simples."""

    print("\n" + "="*70)
    print("🤖 ASSISTENTE AUTÔNOMO - IMPRESSÃO 3D")
    print("="*70 + "\n")

    assistente = AssistenteAutonomo(intervalo_verificacao=5)
    monitor = MonitorSistema(assistente)

    assistente.iniciar()

    # Adiciona algumas requisições de exemplo
    print("\n📋 Adicionando requisições de exemplo...\n")

    assistente.adicionar_requisicao(
        "engrenagem",
        {"modulo": 2.0, "num_dentes": 20},
        prioridade=8
    )

    assistente.adicionar_requisicao(
        "texto",
        {"texto": "TESTE", "tamanho": 20, "altura": 5},
        prioridade=5
    )

    assistente.adicionar_requisicao(
        "etiqueta",
        {"texto": "AUTO_LABEL", "largura": 100, "altura": 50},
        prioridade=5
    )

    # Loop de monitoramento
    try:
        while True:
            time.sleep(10)

            status = assistente.status()
            relatorio = monitor.relatorio()

            print("\n" + "="*70)
            print(f"⏰ {datetime.now().strftime('%H:%M:%S')} - STATUS DO SISTEMA")
            print("="*70)
            print(f"📊 Pendentes: {status['pendentes']}")
            print(f"✅ Processadas: {status['processadas']}")
            print(f"❌ Erros: {status['erros']}")
            print(f"⚡ Velocidade: {relatorio['velocidade_processamento']:.2f} modelos/min")

            if status['pendentes'] == 0 and status['processadas'] > 0:
                print("\n🎉 Todas as requisições foram processadas!")
                break

    except KeyboardInterrupt:
        print("\n\n👋 Encerrando...\n")
        assistente.parar()

        # Relatório final
        print("="*70)
        print("📊 RELATÓRIO FINAL")
        print("="*70)

        relatorio_final = monitor.relatorio()
        print(json.dumps(relatorio_final, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    exemplo_cli()
