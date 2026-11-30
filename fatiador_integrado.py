"""
Fatiador Integrado - Suporte para PrusaSlicer, OrcaSlicer e Cura

Permite fatiar STL e gerar G-code automaticamente.
"""

import subprocess
import json
from pathlib import Path
from typing import Optional, Dict, List, Any
import tempfile
import sys


class FatiadorIntegrado:
    """Integração com fatiadoras 3D."""

    FATIADORAS_KNOWN = {
        "PrusaSlicer": {
            "windows": r"C:\Program Files\Prusa3D\PrusaSlicer\prusa-slicer.exe",
            "linux": "/usr/bin/prusa-slicer",
            "macos": "/Applications/PrusaSlicer.app/Contents/MacOS/PrusaSlicer"
        },
        "OrcaSlicer": {
            "windows": r"C:\Program Files\OrcaSlicer\OrcaSlicer.exe",
            "linux": "/usr/bin/orca-slicer",
            "macos": "/Applications/OrcaSlicer.app/Contents/MacOS/OrcaSlicer"
        },
        "Cura": {
            "windows": r"C:\Program Files\UltiMaker Cura\Cura.exe",
            "linux": "/usr/bin/cura",
            "macos": "/Applications/Cura.app/Contents/MacOS/cura"
        }
    }

    def __init__(self):
        """Inicializa fatiador."""
        self.fatiadora_detectada = None
        self.caminho_executavel = None
        self.detectar_fatiadora()

    def detectar_fatiadora(self) -> Optional[str]:
        """Detecta qual fatiadora está instalada."""
        plataforma = sys.platform

        if plataforma == "win32":
            so_key = "windows"
        elif plataforma == "darwin":
            so_key = "macos"
        else:
            so_key = "linux"

        for nome_fatiadora, caminhos in self.FATIADORAS_KNOWN.items():
            caminho = caminhos.get(so_key)

            if caminho and Path(caminho).exists():
                self.fatiadora_detectada = nome_fatiadora
                self.caminho_executavel = caminho
                return nome_fatiadora

        return None

    def fatiadora_disponivel(self) -> bool:
        """Verifica se tem fatiadora instalada."""
        return self.fatiadora_detectada is not None

    def obter_fatiadora_info(self) -> Dict[str, Any]:
        """Obtém informações da fatiadora detectada."""
        return {
            "nome": self.fatiadora_detectada,
            "caminho": self.caminho_executavel,
            "disponivel": self.fatiadora_disponivel()
        }

    def fatiar_prusa(self, arquivo_stl: str, arquivo_gcode: str = None,
                    perfil: str = "default") -> bool:
        """
        Fatia com PrusaSlicer.

        Args:
            arquivo_stl: Arquivo STL de entrada
            arquivo_gcode: Arquivo G-code de saída
            perfil: Perfil de impressão (default, fast, quality)

        Returns:
            True se sucesso
        """
        if self.fatiadora_detectada != "PrusaSlicer":
            return False

        try:
            if arquivo_gcode is None:
                arquivo_gcode = Path(arquivo_stl).stem + ".gcode"

            cmd = [
                self.caminho_executavel,
                "--slice-to-svg",
                "--output", arquivo_gcode,
                arquivo_stl
            ]

            resultado = subprocess.run(cmd, capture_output=True, timeout=300)

            return resultado.returncode == 0 and Path(arquivo_gcode).exists()

        except Exception as e:
            print(f"Erro ao fatiar com PrusaSlicer: {e}")
            return False

    def fatiar_orca(self, arquivo_stl: str, arquivo_gcode: str = None,
                   perfil: str = "default") -> bool:
        """
        Fatia com OrcaSlicer.

        Args:
            arquivo_stl: Arquivo STL de entrada
            arquivo_gcode: Arquivo G-code de saída
            perfil: Perfil de impressão

        Returns:
            True se sucesso
        """
        if self.fatiadora_detectada != "OrcaSlicer":
            return False

        try:
            if arquivo_gcode is None:
                arquivo_gcode = Path(arquivo_stl).stem + ".gcode"

            cmd = [
                self.caminho_executavel,
                "-s", arquivo_stl,
                "-o", arquivo_gcode
            ]

            resultado = subprocess.run(cmd, capture_output=True, timeout=300)

            return resultado.returncode == 0 and Path(arquivo_gcode).exists()

        except Exception as e:
            print(f"Erro ao fatiar com OrcaSlicer: {e}")
            return False

    def fatiar_cura(self, arquivo_stl: str, arquivo_gcode: str = None,
                   perfil: str = "default") -> bool:
        """
        Fatia com Cura.

        Args:
            arquivo_stl: Arquivo STL de entrada
            arquivo_gcode: Arquivo G-code de saída
            perfil: Perfil de impressão

        Returns:
            True se sucesso
        """
        if self.fatiadora_detectada != "Cura":
            return False

        try:
            if arquivo_gcode is None:
                arquivo_gcode = Path(arquivo_stl).stem + ".gcode"

            cmd = [
                self.caminho_executavel,
                "-s", arquivo_stl,
                "-o", arquivo_gcode
            ]

            resultado = subprocess.run(cmd, capture_output=True, timeout=300)

            return resultado.returncode == 0 and Path(arquivo_gcode).exists()

        except Exception as e:
            print(f"Erro ao fatiar com Cura: {e}")
            return False

    def fatiar_automatico(self, arquivo_stl: str, arquivo_gcode: str = None,
                         perfil: str = "default") -> Dict[str, Any]:
        """
        Fatia automaticamente com fatiadora detectada.

        Args:
            arquivo_stl: Arquivo STL de entrada
            arquivo_gcode: Arquivo G-code de saída (auto-gerado se None)
            perfil: Perfil de impressão

        Returns:
            Dicionário com resultado
        """
        if not self.fatiadora_disponivel():
            return {
                "sucesso": False,
                "erro": "Nenhuma fatiadora instalada detectada",
                "fatiadora": None
            }

        if arquivo_gcode is None:
            arquivo_gcode = Path(arquivo_stl).stem + ".gcode"

        sucesso = False

        if self.fatiadora_detectada == "PrusaSlicer":
            sucesso = self.fatiar_prusa(arquivo_stl, arquivo_gcode, perfil)

        elif self.fatiadora_detectada == "OrcaSlicer":
            sucesso = self.fatiar_orca(arquivo_stl, arquivo_gcode, perfil)

        elif self.fatiadora_detectada == "Cura":
            sucesso = self.fatiar_cura(arquivo_stl, arquivo_gcode, perfil)

        return {
            "sucesso": sucesso,
            "fatiadora": self.fatiadora_detectada,
            "arquivo_entrada": arquivo_stl,
            "arquivo_saida": arquivo_gcode if sucesso else None,
            "tamanho_gcode_mb": Path(arquivo_gcode).stat().st_size / 1024 / 1024 if sucesso else 0
        }

    def obter_tempo_estimado(self, arquivo_gcode: str) -> Optional[float]:
        """
        Extrai tempo de impressão estimado do G-code.

        Args:
            arquivo_gcode: Arquivo G-code

        Returns:
            Tempo em horas (ou None se não conseguir extrair)
        """
        try:
            with open(arquivo_gcode, 'r', encoding='utf-8', errors='ignore') as f:
                conteudo = f.read()

            for linha in conteudo.split('\n'):
                if 'M73' in linha or 'estimated' in linha.lower():
                    partes = linha.split()
                    for i, parte in enumerate(partes):
                        if 'P' in parte and i + 1 < len(partes):
                            try:
                                minutos = int(parte.replace('P', ''))
                                return minutos / 60.0
                            except:
                                pass
        except:
            pass

        return None

    def obter_peso_estimado(self, arquivo_gcode: str, densidade_pla: float = 1.24) -> Optional[float]:
        """
        Estima peso do objeto impresso.

        Args:
            arquivo_gcode: Arquivo G-code
            densidade_pla: Densidade do filamento (g/cm3)

        Returns:
            Peso em gramas
        """
        try:
            volume_mm3 = 0
            diametro_filamento = 1.75
            area_secao = 3.14159 * (diametro_filamento / 2) ** 2

            with open(arquivo_gcode, 'r', encoding='utf-8', errors='ignore') as f:
                for linha in f:
                    if 'G1' in linha and 'E' in linha:
                        partes = linha.split()
                        for parte in partes:
                            if parte.startswith('E'):
                                try:
                                    extrude = float(parte[1:])
                                    volume_mm3 += extrude * area_secao
                                except:
                                    pass

            volume_cm3 = volume_mm3 / 1000
            peso_gramas = volume_cm3 * densidade_pla

            return peso_gramas if peso_gramas > 0 else None

        except:
            return None

    def validar_gcode(self, arquivo_gcode: str) -> Dict[str, Any]:
        """Valida arquivo G-code."""
        try:
            if not Path(arquivo_gcode).exists():
                return {"valido": False, "erro": "Arquivo não encontrado"}

            with open(arquivo_gcode, 'r', encoding='utf-8', errors='ignore') as f:
                linhas = f.readlines()

            if len(linhas) < 10:
                return {"valido": False, "erro": "Arquivo G-code muito pequeno"}

            tem_movimento = any('G1' in l or 'G0' in l for l in linhas)
            tem_extrude = any('E' in l for l in linhas)
            tem_temp = any('M109' in l or 'M104' in l for l in linhas)

            valido = tem_movimento and tem_extrude

            return {
                "valido": valido,
                "linhas": len(linhas),
                "tem_movimento": tem_movimento,
                "tem_extrude": tem_extrude,
                "tem_temperatura": tem_temp,
                "tamanho_mb": Path(arquivo_gcode).stat().st_size / 1024 / 1024
            }

        except Exception as e:
            return {"valido": False, "erro": str(e)}
