"""
Integração com Slicers (PrusaSlicer, OrcaSlicer, Cura).

Permite fatiamento automático e geração de G-code.

Uso:
    from integracao_slicer import SlicerManager

    slicer = SlicerManager(tipo="prusa")
    gcode = slicer.fatiar("modelo.stl", perfil="PLA")
"""

import os
import subprocess
import json
from pathlib import Path
from dataclasses import dataclass
from typing import Optional, List


@dataclass
class PerfilImpressao:
    """Perfil de impressão para slicer."""

    nome: str
    material: str
    temperatura_extrusor: int
    temperatura_cama: int
    velocidade_impressao: int
    altura_camada: float
    suporte: bool
    infill: int
    ventilador: int

    def para_dict(self) -> dict:
        """Converte para dicionário."""
        return {
            "nome": self.nome,
            "material": self.material,
            "temperatura_extrusor": self.temperatura_extrusor,
            "temperatura_cama": self.temperatura_cama,
            "velocidade_impressao": self.velocidade_impressao,
            "altura_camada": self.altura_camada,
            "suporte": self.suporte,
            "infill": self.infill,
            "ventilador": self.ventilador
        }


# Perfis pré-configurados
PERFIS = {
    "PLA": PerfilImpressao(
        nome="PLA",
        material="PLA",
        temperatura_extrusor=200,
        temperatura_cama=60,
        velocidade_impressao=50,
        altura_camada=0.2,
        suporte=False,
        infill=20,
        ventilador=100
    ),
    "PETG": PerfilImpressao(
        nome="PETG",
        material="PETG",
        temperatura_extrusor=240,
        temperatura_cama=80,
        velocidade_impressao=40,
        altura_camada=0.2,
        suporte=True,
        infill=20,
        ventilador=50
    ),
    "TPU": PerfilImpressao(
        nome="TPU",
        material="TPU",
        temperatura_extrusor=220,
        temperatura_cama=60,
        velocidade_impressao=25,
        altura_camada=0.3,
        suporte=False,
        infill=100,
        ventilador=0
    ),
    "ABS": PerfilImpressao(
        nome="ABS",
        material="ABS",
        temperatura_extrusor=240,
        temperatura_cama=100,
        velocidade_impressao=30,
        altura_camada=0.2,
        suporte=True,
        infill=20,
        ventilador=0
    ),
}


class SlicerManager:
    """Gerenciador de integração com slicers."""

    def __init__(self, tipo: str = "prusa"):
        """
        Inicializa o gerenciador.

        Args:
            tipo: "prusa", "orca", "cura"
        """
        self.tipo = tipo.lower()
        self.executavel = self._encontrar_executavel()

    def _encontrar_executavel(self) -> Optional[str]:
        """Encontra o executável do slicer no sistema."""

        caminhos = {
            "prusa": [
                r"C:\Program Files\Prusa Research\PrusaSlicer\prusa-slicer-console.exe",
                r"C:\Program Files (x86)\Prusa Research\PrusaSlicer\prusa-slicer-console.exe",
                "/Applications/PrusaSlicer.app/Contents/MacOS/prusa-slicer-console",
                "/usr/bin/prusa-slicer-console",
            ],
            "orca": [
                r"C:\Program Files\OrcaSlicer\orca-slicer-console.exe",
                r"C:\Program Files (x86)\OrcaSlicer\orca-slicer-console.exe",
            ],
            "cura": [
                r"C:\Program Files\Ultimaker Cura 5\CuraEngine.exe",
                "/Applications/Cura.app/Contents/MacOS/CuraEngine",
            ]
        }

        for caminho in caminhos.get(self.tipo, []):
            if os.path.exists(caminho):
                return caminho

        return None

    def validar_instalacao(self) -> bool:
        """Verifica se o slicer está instalado."""
        return self.executavel is not None

    def fatiar(self, arquivo_stl: str, perfil: str = "PLA",
               arquivo_saida: Optional[str] = None) -> Optional[str]:
        """
        Fatiador um modelo STL.

        Args:
            arquivo_stl: Caminho do arquivo STL
            perfil: Nome do perfil ("PLA", "PETG", etc)
            arquivo_saida: Caminho de saída (default: arquivo.gcode)

        Returns:
            Caminho do arquivo G-code ou None se falhar
        """

        if not Path(arquivo_stl).exists():
            print(f"❌ Arquivo não encontrado: {arquivo_stl}")
            return None

        if not self.validar_instalacao():
            print(f"❌ Slicer {self.tipo} não está instalado")
            return None

        if perfil not in PERFIS:
            print(f"❌ Perfil desconhecido: {perfil}")
            return None

        if arquivo_saida is None:
            arquivo_saida = Path(arquivo_stl).stem + ".gcode"

        # Monta comando baseado no tipo de slicer
        if self.tipo == "prusa":
            cmd = self._montar_comando_prusa(arquivo_stl, perfil, arquivo_saida)
        elif self.tipo == "orca":
            cmd = self._montar_comando_orca(arquivo_stl, perfil, arquivo_saida)
        elif self.tipo == "cura":
            cmd = self._montar_comando_cura(arquivo_stl, perfil, arquivo_saida)
        else:
            print(f"❌ Slicer não suportado: {self.tipo}")
            return None

        try:
            print(f"⏳ Fatiando com {self.tipo}...")
            subprocess.run(cmd, check=True, capture_output=True)
            print(f"✅ G-code gerado: {arquivo_saida}")
            return arquivo_saida

        except subprocess.CalledProcessError as e:
            print(f"❌ Erro ao fatiar: {e}")
            return None

    def _montar_comando_prusa(self, stl: str, perfil: str, saida: str) -> List[str]:
        """Monta comando para PrusaSlicer."""

        prof = PERFIS[perfil]

        cmd = [
            self.executavel,
            "--export-gcode",
            "--slice",
            stl,
            "-o", saida,
            "--nozzle-diameter", "0.4",
            "--layer-height", str(prof.altura_camada),
            "--infill", str(prof.infill),
            "--temperature", str(prof.temperatura_extrusor),
            "--bed-temperature", str(prof.temperatura_cama),
        ]

        if prof.suporte:
            cmd.append("--support-material")

        return cmd

    def _montar_comando_orca(self, stl: str, perfil: str, saida: str) -> List[str]:
        """Monta comando para OrcaSlicer."""

        prof = PERFIS[perfil]

        cmd = [
            self.executavel,
            "--export-gcode",
            stl,
            "-o", saida,
            "--filament-preset", prof.material,
        ]

        return cmd

    def _montar_comando_cura(self, stl: str, perfil: str, saida: str) -> List[str]:
        """Monta comando para Cura."""

        prof = PERFIS[perfil]

        cmd = [
            self.executavel,
            "-j", stl,
            "-o", saida,
            "-s", "temperature=" + str(prof.temperatura_extrusor),
            "-s", "bed_temperature=" + str(prof.temperatura_cama),
        ]

        return cmd

    def listar_perfis(self) -> dict:
        """Lista todos os perfis disponíveis."""
        return {nome: prof.para_dict() for nome, prof in PERFIS.items()}

    def criar_perfil_customizado(self, nome: str, **kwargs) -> PerfilImpressao:
        """
        Cria um perfil customizado.

        Args:
            nome: Nome do perfil
            **kwargs: Parâmetros

        Returns:
            Novo perfil
        """

        # Padrão baseado em PLA
        prof = PerfilImpressao(
            nome=nome,
            material=kwargs.get("material", "PLA"),
            temperatura_extrusor=kwargs.get("temperatura_extrusor", 200),
            temperatura_cama=kwargs.get("temperatura_cama", 60),
            velocidade_impressao=kwargs.get("velocidade_impressao", 50),
            altura_camada=kwargs.get("altura_camada", 0.2),
            suporte=kwargs.get("suporte", False),
            infill=kwargs.get("infill", 20),
            ventilador=kwargs.get("ventilador", 100),
        )

        PERFIS[nome] = prof
        return prof


class ValidadorModelo:
    """Valida modelos para impressibilidade."""

    @staticmethod
    def validar(arquivo_stl: str) -> dict:
        """
        Valida um modelo para impressão.

        Args:
            arquivo_stl: Caminho do arquivo

        Returns:
            Dicionário com problemas encontrados
        """

        try:
            import trimesh

            malha = trimesh.load(arquivo_stl)

            problemas = []
            avisos = []

            # Checks
            if not malha.is_valid:
                problemas.append("Malha inválida")

            if not malha.is_watertight:
                problemas.append("Malha não está fechada (vazamentos)")

            # Verifica tamanho
            extents = malha.extents
            if max(extents) > 200:
                avisos.append(f"Modelo muito grande ({max(extents):.0f}mm)")

            if min(extents) < 5:
                avisos.append(f"Modelo muito pequeno ({min(extents):.1f}mm)")

            # Verifica paredes finas
            volume = malha.volume
            area = malha.area

            if area > 0:
                media_espessura = volume / area
                if media_espessura < 1.2:
                    avisos.append("Paredes finas - pode precisar de suporte")

            return {
                "válido": len(problemas) == 0,
                "problemas": problemas,
                "avisos": avisos,
                "dimensoes": {
                    "x": float(extents[0]),
                    "y": float(extents[1]),
                    "z": float(extents[2]),
                },
                "volume": float(volume),
                "area": float(area),
            }

        except Exception as e:
            return {
                "válido": False,
                "erro": str(e)
            }


def exemplo_uso():
    """Exemplo de uso."""

    print("╔════════════════════════════════════════════════════════════╗")
    print("║      Integração com Slicers - Exemplo de Uso              ║")
    print("╚════════════════════════════════════════════════════════════╝\n")

    # Cria gerenciador
    slicer = SlicerManager(tipo="prusa")

    # Verifica instalação
    if slicer.validar_instalacao():
        print("✅ PrusaSlicer encontrado")

        # Lista perfis
        print("\n📋 Perfis disponíveis:")
        for nome, prof in slicer.listar_perfis().items():
            print(f"  • {nome}")

        # Exemplo: fatiar modelo
        # resultado = slicer.fatiar("modelo.stl", perfil="PLA", arquivo_saida="modelo.gcode")

    else:
        print("❌ PrusaSlicer não encontrado no sistema")
        print("\nPara instalar:")
        print("  Windows: https://www.prusa3d.com/en/prusaslicer/")
        print("  Linux: sudo apt install prusa-slicer")
        print("  Mac: brew install prusa-slicer")

    # Validador
    print("\n🛠️  Validador de Modelos:")
    print("  Uso: ValidadorModelo.validar('modelo.stl')")


if __name__ == "__main__":
    exemplo_uso()
