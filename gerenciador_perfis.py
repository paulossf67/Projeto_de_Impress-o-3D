"""
Gerenciador de Perfis e Presets.

Salva e carrega configurações de impressão.

Uso:
    from gerenciador_perfis import GerenciadorPerfis

    gerenciador = GerenciadorPerfis()
    gerenciador.criar_perfil("meu_pla", tipo="PLA", ...)
    gerenciador.salvar()
"""

import json
from pathlib import Path
from typing import Dict, Optional, List
from dataclasses import dataclass, asdict
from datetime import datetime


@dataclass
class ConfiguracaoModelo:
    """Configuração de um modelo 3D."""

    nome: str
    tipo_modelo: str  # "engrenagem", "texto", "relevo", "outro"
    parametros: Dict
    tamanho_estimado_mb: float = 0.0
    tempo_impressao_horas: float = 0.0
    peso_gramas: float = 0.0
    complexidade: str = "normal"  # "simples", "normal", "complexo"
    notas: str = ""
    data_criacao: str = ""

    def __post_init__(self):
        if not self.data_criacao:
            self.data_criacao = datetime.now().isoformat()


@dataclass
class ConfiguracaoImpressora:
    """Configuração de impressora."""

    nome: str
    modelo: str  # "Prusa i3 MK3S+", "Ender 3", etc
    area_impressao_x: float
    area_impressao_y: float
    area_impressao_z: float
    nozzle_diametro: float = 0.4
    velocidade_padrao: int = 50  # mm/s
    slicer_padrao: str = "prusa"
    notas: str = ""


@dataclass
class PerfilMaterial:
    """Perfil de um material."""

    nome: str
    material: str
    temperatura_extrusor: int
    temperatura_cama: int
    velocidade_impressao: int
    altura_camada: float = 0.2
    infill: int = 20
    ventilador: int = 100
    suporte_automatico: bool = False
    tempo_secagem_horas: int = 0
    notas: str = ""


class GerenciadorPerfis:
    """Gerenciador centralizado de perfis e configurações."""

    def __init__(self, arquivo_config: str = "saidas/perfis_config.json"):
        """
        Inicializa o gerenciador.

        Args:
            arquivo_config: Caminho do arquivo de configuração
        """
        self.arquivo_config = Path(arquivo_config)
        self.arquivo_config.parent.mkdir(exist_ok=True)

        # Containers
        self.perfis_materiais: Dict[str, PerfilMaterial] = {}
        self.configuracoes_impressoras: Dict[str, ConfiguracaoImpressora] = {}
        self.modelos_salvos: Dict[str, ConfiguracaoModelo] = {}
        self.presets: Dict[str, Dict] = {}

        # Carrega configurações
        self._carregar()
        self._inicializar_padoes()

    def _inicializar_padoes(self):
        """Inicializa configurações padrão."""

        # Materiais padrão
        self.perfis_materiais["PLA"] = PerfilMaterial(
            nome="PLA",
            material="PLA",
            temperatura_extrusor=200,
            temperatura_cama=60,
            velocidade_impressao=50,
            altura_camada=0.2,
            infill=20,
            ventilador=100,
        )

        self.perfis_materiais["PETG"] = PerfilMaterial(
            nome="PETG",
            material="PETG",
            temperatura_extrusor=240,
            temperatura_cama=80,
            velocidade_impressao=40,
            altura_camada=0.2,
            infill=20,
            ventilador=50,
        )

        # Impressoras padrão
        self.configuracoes_impressoras["Prusa MK3S+"] = ConfiguracaoImpressora(
            nome="Prusa i3 MK3S+",
            modelo="Prusa i3 MK3S+",
            area_impressao_x=250,
            area_impressao_y=210,
            area_impressao_z=210,
        )

        self.configuracoes_impressoras["Ender 3"] = ConfiguracaoImpressora(
            nome="Ender 3",
            modelo="Ender 3",
            area_impressao_x=235,
            area_impressao_y=235,
            area_impressao_z=250,
        )

    def criar_perfil_material(self, nome: str, material: str, **kwargs) -> PerfilMaterial:
        """
        Cria um novo perfil de material.

        Args:
            nome: Nome identificador
            material: Nome do material
            **kwargs: Parâmetros

        Returns:
            Novo perfil
        """

        perfil = PerfilMaterial(
            nome=nome,
            material=material,
            temperatura_extrusor=kwargs.get("temperatura_extrusor", 200),
            temperatura_cama=kwargs.get("temperatura_cama", 60),
            velocidade_impressao=kwargs.get("velocidade_impressao", 50),
            altura_camada=kwargs.get("altura_camada", 0.2),
            infill=kwargs.get("infill", 20),
            ventilador=kwargs.get("ventilador", 100),
            suporte_automatico=kwargs.get("suporte_automatico", False),
            notas=kwargs.get("notas", ""),
        )

        self.perfis_materiais[nome] = perfil
        print(f"✅ Perfil '{nome}' criado")
        return perfil

    def criar_configuracao_impressora(self, nome: str, modelo: str, **kwargs) -> ConfiguracaoImpressora:
        """
        Cria uma configuração de impressora.

        Args:
            nome: Nome identificador
            modelo: Modelo da impressora
            **kwargs: Parâmetros

        Returns:
            Nova configuração
        """

        config = ConfiguracaoImpressora(
            nome=nome,
            modelo=modelo,
            area_impressao_x=kwargs.get("area_impressao_x", 200),
            area_impressao_y=kwargs.get("area_impressao_y", 200),
            area_impressao_z=kwargs.get("area_impressao_z", 200),
            nozzle_diametro=kwargs.get("nozzle_diametro", 0.4),
            velocidade_padrao=kwargs.get("velocidade_padrao", 50),
        )

        self.configuracoes_impressoras[nome] = config
        print(f"✅ Impressora '{nome}' adicionada")
        return config

    def criar_preset(self, nome: str, impressora: str, material: str,
                     model_config: Optional[Dict] = None) -> Dict:
        """
        Cria um preset (combinação de impressora + material + modelo).

        Args:
            nome: Nome do preset
            impressora: Chave da impressora
            material: Chave do material
            model_config: Configuração do modelo (opcional)

        Returns:
            Novo preset
        """

        if impressora not in self.configuracoes_impressoras:
            print(f"❌ Impressora não encontrada: {impressora}")
            return {}

        if material not in self.perfis_materiais:
            print(f"❌ Material não encontrado: {material}")
            return {}

        preset = {
            "nome": nome,
            "impressora": impressora,
            "material": material,
            "modelo_config": model_config or {},
            "data_criacao": datetime.now().isoformat(),
        }

        self.presets[nome] = preset
        print(f"✅ Preset '{nome}' criado")
        return preset

    def registrar_modelo(self, nome: str, tipo: str, parametros: Dict,
                        **kwargs) -> ConfiguracaoModelo:
        """
        Registra um modelo gerado.

        Args:
            nome: Nome do modelo
            tipo: Tipo ("engrenagem", "texto", "relevo", etc)
            parametros: Dicionário com parâmetros
            **kwargs: Metadados adicionais

        Returns:
            Configuração do modelo
        """

        config = ConfiguracaoModelo(
            nome=nome,
            tipo_modelo=tipo,
            parametros=parametros,
            tamanho_estimado_mb=kwargs.get("tamanho_mb", 0.0),
            tempo_impressao_horas=kwargs.get("tempo_horas", 0.0),
            peso_gramas=kwargs.get("peso_g", 0.0),
            complexidade=kwargs.get("complexidade", "normal"),
            notas=kwargs.get("notas", ""),
        )

        self.modelos_salvos[nome] = config
        print(f"✅ Modelo '{nome}' registrado")
        return config

    def obter_recomendacoes(self, tipo_modelo: str) -> Dict:
        """
        Retorna recomendações para um tipo de modelo.

        Args:
            tipo_modelo: "engrenagem", "texto", "relevo", etc

        Returns:
            Dicionário com recomendações
        """

        recomendacoes = {
            "engrenagem": {
                "material": "PLA",
                "altura_camada": 0.2,
                "infill": 20,
                "suporte": False,
                "dica": "Use folga de 0.2mm entre dentes para FDM",
            },
            "texto": {
                "material": "PLA",
                "altura_camada": 0.1,
                "infill": 100,
                "suporte": True,
                "dica": "Texto fino precisa de suporte",
            },
            "relevo": {
                "material": "PLA",
                "altura_camada": 0.2,
                "infill": 10,
                "suporte": False,
                "dica": "Simplifique para reduzir tempo de impressão",
            },
            "padrão": {
                "material": "PLA",
                "altura_camada": 0.2,
                "infill": 15,
                "suporte": False,
                "dica": "Comece com estas configurações",
            }
        }

        return recomendacoes.get(tipo_modelo, recomendacoes["padrão"])

    def listar_perfis(self) -> List[str]:
        """Lista todos os perfis de material."""
        return list(self.perfis_materiais.keys())

    def listar_impressoras(self) -> List[str]:
        """Lista todas as impressoras."""
        return list(self.configuracoes_impressoras.keys())

    def listar_presets(self) -> List[str]:
        """Lista todos os presets."""
        return list(self.presets.keys())

    def listar_modelos(self) -> List[str]:
        """Lista todos os modelos registrados."""
        return list(self.modelos_salvos.keys())

    def obter_perfil(self, nome: str) -> Optional[PerfilMaterial]:
        """Obtém um perfil de material."""
        return self.perfis_materiais.get(nome)

    def obter_impressora(self, nome: str) -> Optional[ConfiguracaoImpressora]:
        """Obtém uma configuração de impressora."""
        return self.configuracoes_impressoras.get(nome)

    def obter_preset(self, nome: str) -> Optional[Dict]:
        """Obtém um preset."""
        return self.presets.get(nome)

    def obter_modelo(self, nome: str) -> Optional[ConfiguracaoModelo]:
        """Obtém um modelo registrado."""
        return self.modelos_salvos.get(nome)

    def deletar_perfil(self, nome: str) -> bool:
        """Deleta um perfil de material."""
        if nome in self.perfis_materiais and nome not in ["PLA", "PETG"]:
            del self.perfis_materiais[nome]
            print(f"✅ Perfil '{nome}' deletado")
            return True
        return False

    def deletar_preset(self, nome: str) -> bool:
        """Deleta um preset."""
        if nome in self.presets:
            del self.presets[nome]
            print(f"✅ Preset '{nome}' deletado")
            return True
        return False

    def deletar_modelo(self, nome: str) -> bool:
        """Deleta um modelo."""
        if nome in self.modelos_salvos:
            del self.modelos_salvos[nome]
            print(f"✅ Modelo '{nome}' deletado")
            return True
        return False

    def salvar(self):
        """Salva todas as configurações em arquivo JSON."""

        config_dict = {
            "versao": "1.0",
            "timestamp": datetime.now().isoformat(),
            "perfis_materiais": {
                nome: asdict(perfil)
                for nome, perfil in self.perfis_materiais.items()
            },
            "configuracoes_impressoras": {
                nome: asdict(config)
                for nome, config in self.configuracoes_impressoras.items()
            },
            "presets": self.presets,
            "modelos_salvos": {
                nome: asdict(modelo)
                for nome, modelo in self.modelos_salvos.items()
            }
        }

        with open(self.arquivo_config, 'w', encoding='utf-8') as f:
            json.dump(config_dict, f, indent=2, ensure_ascii=False)

        print(f"✅ Configurações salvas em: {self.arquivo_config}")

    def _carregar(self):
        """Carrega configurações do arquivo."""

        if not self.arquivo_config.exists():
            return

        try:
            with open(self.arquivo_config, 'r', encoding='utf-8') as f:
                config_dict = json.load(f)

            # Carrega perfis
            for nome, dados in config_dict.get("perfis_materiais", {}).items():
                self.perfis_materiais[nome] = PerfilMaterial(**dados)

            # Carrega impressoras
            for nome, dados in config_dict.get("configuracoes_impressoras", {}).items():
                self.configuracoes_impressoras[nome] = ConfiguracaoImpressora(**dados)

            # Carrega presets
            self.presets = config_dict.get("presets", {})

            # Carrega modelos
            for nome, dados in config_dict.get("modelos_salvos", {}).items():
                self.modelos_salvos[nome] = ConfiguracaoModelo(**dados)

            print(f"✅ Configurações carregadas de: {self.arquivo_config}")

        except Exception as e:
            print(f"⚠️  Erro ao carregar configurações: {e}")

    def relatorio(self):
        """Gera relatório das configurações."""

        print("\n" + "="*60)
        print("📊 RELATÓRIO DE CONFIGURAÇÕES")
        print("="*60)

        print(f"\n📋 Materiais: {len(self.perfis_materiais)}")
        for nome in self.perfis_materiais:
            print(f"   • {nome}")

        print(f"\n🖨️  Impressoras: {len(self.configuracoes_impressoras)}")
        for nome in self.configuracoes_impressoras:
            print(f"   • {nome}")

        print(f"\n⚙️  Presets: {len(self.presets)}")
        for nome in self.presets:
            print(f"   • {nome}")

        print(f"\n📁 Modelos Salvos: {len(self.modelos_salvos)}")
        for nome in self.modelos_salvos:
            print(f"   • {nome}")

        print("\n" + "="*60)


def exemplo_uso():
    """Exemplo de uso."""

    print("\n" + "="*60)
    print("GERENCIADOR DE PERFIS - EXEMPLO DE USO")
    print("="*60 + "\n")

    # Cria gerenciador
    gerenciador = GerenciadorPerfis()

    # Cria novo perfil
    gerenciador.criar_perfil_material(
        "PLA_CUSTOM",
        "PLA",
        temperatura_extrusor=205,
        velocidade_impressao=55,
        notas="PLA customizado para melhor qualidade"
    )

    # Cria preset
    gerenciador.criar_preset(
        "Engrenagem_Rápida",
        "Prusa MK3S+",
        "PLA_CUSTOM"
    )

    # Registra modelo
    gerenciador.registrar_modelo(
        "Engrenagem_1",
        "engrenagem",
        {"modulo": 2.0, "dentes": 20},
        tamanho_mb=2.5,
        tempo_horas=1.5,
        peso_g=15
    )

    # Exibe relatório
    gerenciador.relatorio()

    # Salva
    gerenciador.salvar()


if __name__ == "__main__":
    exemplo_uso()
