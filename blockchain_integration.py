"""
Blockchain Integration - Auditoria e histórico imutável

Funcionalidades:
- Blockchain para histórico de impressões
- Smart contracts (simulados)
- Verificação de integridade
- Auditoria completa
- Certificado digital
"""

import hashlib
import json
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum
from dataclasses import dataclass, asdict

from logging_config import logger_app


class BlockType(str, Enum):
    """Tipos de bloco."""
    GENESIS = "genesis"
    MODELO = "modelo"
    IMPRESSAO = "impressao"
    ALERTA = "alerta"
    MANUTENCAO = "manutencao"


@dataclass
class BlockData:
    """Dados de um bloco."""
    tipo: BlockType
    timestamp: str
    conteudo: Dict[str, Any]
    usuario_id: Optional[int] = None
    impressora_id: Optional[int] = None

    def to_dict(self) -> dict:
        """Converte para dicionário."""
        return {
            "tipo": self.tipo.value,
            "timestamp": self.timestamp,
            "conteudo": self.conteudo,
            "usuario_id": self.usuario_id,
            "impressora_id": self.impressora_id
        }


class Block:
    """Bloco da blockchain."""

    def __init__(
        self,
        indice: int,
        dados: BlockData,
        hash_anterior: str = None,
        nonce: int = 0
    ):
        self.indice = indice
        self.dados = dados
        self.hash_anterior = hash_anterior or "0" * 64
        self.nonce = nonce
        self.timestamp = datetime.now().isoformat()
        self.hash = self._calcular_hash()

    def _calcular_hash(self) -> str:
        """Calcula hash do bloco."""
        conteudo = {
            "indice": self.indice,
            "dados": self.dados.to_dict(),
            "hash_anterior": self.hash_anterior,
            "timestamp": self.timestamp,
            "nonce": self.nonce
        }

        conteudo_str = json.dumps(conteudo, sort_keys=True)
        return hashlib.sha256(conteudo_str.encode()).hexdigest()

    def mine(self, dificuldade: int = 2):
        """Faz prova de trabalho (mining)."""
        alvo = "0" * dificuldade

        while not self.hash.startswith(alvo):
            self.nonce += 1
            self.hash = self._calcular_hash()

        logger_app.info(
            f"Bloco #{self.indice} minerado",
            extra={"nonce": self.nonce, "hash": self.hash[:8]}
        )

    def to_dict(self) -> dict:
        """Converte para dicionário."""
        return {
            "indice": self.indice,
            "dados": self.dados.to_dict(),
            "hash_anterior": self.hash_anterior,
            "hash": self.hash,
            "timestamp": self.timestamp,
            "nonce": self.nonce
        }


class Blockchain:
    """Blockchain para auditoria."""

    def __init__(self, dificuldade: int = 1):
        self.cadeia: List[Block] = []
        self.dificuldade = dificuldade
        self.criar_bloco_genesis()

    def criar_bloco_genesis(self):
        """Cria bloco inicial."""
        dados = BlockData(
            tipo=BlockType.GENESIS,
            timestamp=datetime.now().isoformat(),
            conteudo={"mensagem": "Bloco inicial da blockchain"}
        )

        bloco = Block(0, dados)
        bloco.mine(self.dificuldade)
        self.cadeia.append(bloco)

        logger_app.info("Blockchain inicializada com bloco Genesis")

    def adicionar_bloco(self, dados: BlockData) -> Block:
        """Adiciona novo bloco à cadeia."""
        hash_anterior = self.cadeia[-1].hash
        indice = len(self.cadeia)

        bloco = Block(indice, dados, hash_anterior)
        bloco.mine(self.dificuldade)

        self.cadeia.append(bloco)

        logger_app.info(
            f"Bloco adicionado: {dados.tipo.value}",
            extra={"indice": indice, "hash": bloco.hash[:8]}
        )

        return bloco

    def validar(self) -> bool:
        """Valida integridade da blockchain."""
        for i in range(1, len(self.cadeia)):
            bloco_atual = self.cadeia[i]
            bloco_anterior = self.cadeia[i-1]

            # Verifica hash anterior
            if bloco_atual.hash_anterior != bloco_anterior.hash:
                logger_app.error(f"Blockchain quebrada no bloco {i}")
                return False

            # Recalcula hash
            if bloco_atual.hash != bloco_atual._calcular_hash():
                logger_app.error(f"Hash inválido no bloco {i}")
                return False

        logger_app.info("Blockchain validada com sucesso")
        return True

    def obter_historico(self, tipo: Optional[BlockType] = None) -> List[Dict]:
        """Obtém histórico de blocos."""
        historico = []

        for bloco in self.cadeia[1:]:  # Pula bloco Genesis
            if tipo is None or bloco.dados.tipo == tipo:
                historico.append(bloco.to_dict())

        return historico

    def obter_hash_atual(self) -> str:
        """Obtém hash do último bloco."""
        return self.cadeia[-1].hash


class SmartContract:
    """Smart contract simulado."""

    def __init__(self, nome: str, versao: str):
        self.nome = nome
        self.versao = versao
        self.criado_em = datetime.now().isoformat()
        self.execucoes = []

    def executar(
        self,
        funcao: str,
        parametros: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Executa função do contrato."""

        resultado = {
            "contrato": self.nome,
            "funcao": funcao,
            "parametros": parametros,
            "timestamp": datetime.now().isoformat(),
            "status": "sucesso"
        }

        # Lógica de contrato (exemplos)
        if funcao == "validar_impressao":
            resultado["valido"] = True
            resultado["score"] = 95.5

        elif funcao == "certificar_modelo":
            resultado["certificado"] = {
                "id": "CERT-" + hashlib.md5(
                    str(parametros).encode()
                ).hexdigest()[:8].upper(),
                "valido_ate": (
                    datetime.now().replace(year=datetime.now().year + 1)
                ).isoformat()
            }

        elif funcao == "registrar_manutencao":
            resultado["manutencao_id"] = "MAINT-" + str(len(self.execucoes) + 1)

        self.execucoes.append(resultado)

        logger_app.info(
            f"Smart contract executado: {funcao}",
            extra={"contrato": self.nome, "status": resultado["status"]}
        )

        return resultado

    def obter_hash_contrato(self) -> str:
        """Obtém hash do contrato (identificador único)."""
        conteudo = {
            "nome": self.nome,
            "versao": self.versao,
            "criado_em": self.criado_em
        }
        conteudo_str = json.dumps(conteudo, sort_keys=True)
        return hashlib.sha256(conteudo_str.encode()).hexdigest()


class GerenciadorAuditoria:
    """Gerenciador de auditoria via blockchain."""

    def __init__(self):
        self.blockchain = Blockchain(dificuldade=1)
        self.contratos: Dict[str, SmartContract] = {}

    def registrar_impressao(
        self,
        modelo_id: int,
        impressora_id: int,
        usuario_id: int,
        detalhes: Dict[str, Any]
    ) -> str:
        """Registra impressão na blockchain."""

        dados = BlockData(
            tipo=BlockType.IMPRESSAO,
            timestamp=datetime.now().isoformat(),
            conteudo={
                "modelo_id": modelo_id,
                "impressora_id": impressora_id,
                "detalhes": detalhes
            },
            usuario_id=usuario_id,
            impressora_id=impressora_id
        )

        bloco = self.blockchain.adicionar_bloco(dados)

        logger_app.info(
            "Impressão registrada na blockchain",
            extra={"modelo_id": modelo_id, "hash": bloco.hash[:8]}
        )

        return bloco.hash

    def registrar_modelo(
        self,
        modelo_id: int,
        usuario_id: int,
        detalhes: Dict[str, Any]
    ) -> str:
        """Registra modelo na blockchain."""

        dados = BlockData(
            tipo=BlockType.MODELO,
            timestamp=datetime.now().isoformat(),
            conteudo={
                "modelo_id": modelo_id,
                "detalhes": detalhes
            },
            usuario_id=usuario_id
        )

        bloco = self.blockchain.adicionar_bloco(dados)
        return bloco.hash

    def registrar_alerta(
        self,
        titulo: str,
        severidade: str,
        impressora_id: int
    ) -> str:
        """Registra alerta na blockchain."""

        dados = BlockData(
            tipo=BlockType.ALERTA,
            timestamp=datetime.now().isoformat(),
            conteudo={
                "titulo": titulo,
                "severidade": severidade,
                "timestamp": datetime.now().isoformat()
            },
            impressora_id=impressora_id
        )

        bloco = self.blockchain.adicionar_bloco(dados)
        return bloco.hash

    def certificar_modelo(
        self,
        modelo_id: int,
        parametros_verificados: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Certifica modelo via smart contract."""

        # Obtém ou cria contrato
        contrato_nome = "CertificadorModelos"
        if contrato_nome not in self.contratos:
            self.contratos[contrato_nome] = SmartContract(
                contrato_nome, "1.0"
            )

        contrato = self.contratos[contrato_nome]

        # Executa certificação
        resultado = contrato.executar(
            "certificar_modelo",
            {"modelo_id": modelo_id, "parametros": parametros_verificados}
        )

        # Registra na blockchain
        dados = BlockData(
            tipo=BlockType.MODELO,
            timestamp=datetime.now().isoformat(),
            conteudo={
                "certificado": resultado["certificado"],
                "modelo_id": modelo_id
            }
        )

        bloco = self.blockchain.adicionar_bloco(dados)
        resultado["blockchain_hash"] = bloco.hash

        logger_app.info(
            "Modelo certificado",
            extra={
                "modelo_id": modelo_id,
                "certificado": resultado["certificado"]["id"]
            }
        )

        return resultado

    def obter_auditoria_completa(
        self,
        modelo_id: Optional[int] = None
    ) -> Dict[str, Any]:
        """Obtém auditoria completa."""

        historico = self.blockchain.obter_historico()

        # Filtra por modelo se necessário
        if modelo_id:
            historico = [
                b for b in historico
                if b["dados"]["conteudo"].get("modelo_id") == modelo_id
            ]

        return {
            "total_blocos": len(self.blockchain.cadeia),
            "blockchain_valida": self.blockchain.validar(),
            "hash_atual": self.blockchain.obter_hash_atual(),
            "historico": historico,
            "timestamp_auditoria": datetime.now().isoformat()
        }

    def obter_certificado_verificacao(
        self,
        modelo_id: int
    ) -> Dict[str, Any]:
        """Obtém certificado de verificação."""

        certificado = {
            "modelo_id": modelo_id,
            "verificado": True,
            "data_verificacao": datetime.now().isoformat(),
            "blockchain_hash": self.blockchain.obter_hash_atual(),
            "valido_ate": (
                datetime.now().replace(year=datetime.now().year + 1)
            ).isoformat(),
            "assinatura_digital": hashlib.sha256(
                str(modelo_id).encode()
            ).hexdigest()
        }

        return certificado


if __name__ == "__main__":
    print("\n" + "="*70)
    print("BLOCKCHAIN - TESTE")
    print("="*70)

    # Teste Blockchain
    print("\n1. Blockchain:")
    bc = Blockchain()

    # Adiciona blocos
    dados1 = BlockData(
        tipo=BlockType.IMPRESSAO,
        timestamp=datetime.now().isoformat(),
        conteudo={"modelo": "Engrenagem", "tempo": 2.5}
    )
    bloco1 = bc.adicionar_bloco(dados1)
    print(f"   Bloco 1: {bloco1.hash[:8]}...")

    # Valida
    valida = bc.validar()
    print(f"   Blockchain válida: {valida}")

    # Teste Smart Contract
    print("\n2. Smart Contract:")
    contrato = SmartContract("TestContract", "1.0")
    resultado = contrato.executar("certificar_modelo", {"modelo_id": 1})
    print(f"   Certificado: {resultado['certificado']['id']}")

    # Teste Auditoria
    print("\n3. Gerenciador de Auditoria:")
    auditor = GerenciadorAuditoria()
    hash_impressao = auditor.registrar_impressao(
        modelo_id=1,
        impressora_id=1,
        usuario_id=100,
        detalhes={"sucesso": True, "tempo": 2.5}
    )
    print(f"   Impressão registrada: {hash_impressao[:8]}...")

    # Certifica modelo
    cert = auditor.certificar_modelo(
        modelo_id=1,
        parametros_verificados={"qualidade": "alta"}
    )
    print(f"   Modelo certificado: {cert['certificado']['id']}")

    # Auditoria completa
    auditoria = auditor.obter_auditoria_completa()
    print(f"   Total de blocos: {auditoria['total_blocos']}")
    print(f"   Blockchain válida: {auditoria['blockchain_valida']}")

    print("\n✓ Blockchain configurada")
    print("="*70 + "\n")
