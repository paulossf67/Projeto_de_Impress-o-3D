"""
Visualizador 3D - Preview de modelos STL em tempo real

Integra visualização 3D com OpenGL via trimesh.
"""

import numpy as np
from pathlib import Path
from typing import Optional, Tuple
import trimesh


class Visualizador3D:
    """Visualizador de modelos 3D com trimesh."""

    def __init__(self, caminho_arquivo: str):
        """
        Args:
            caminho_arquivo: Caminho do arquivo STL/OBJ/PLY
        """
        self.caminho = Path(caminho_arquivo)
        self.malha = None
        self.carregada = False

        if self.caminho.exists():
            try:
                self.malha = trimesh.load(str(self.caminho))
                self.carregada = True
            except Exception as e:
                print(f"Erro ao carregar: {e}")

    def obter_info(self) -> dict:
        """Obtém informações do modelo."""
        if not self.carregada:
            return {}

        return {
            "arquivo": self.caminho.name,
            "vertices": len(self.malha.vertices),
            "faces": len(self.malha.faces),
            "tamanho_mb": self.caminho.stat().st_size / 1024 / 1024,
            "volume_mm3": self.malha.volume,
            "area_mm2": self.malha.area,
            "é_fechada": self.malha.is_watertight,
            "centroide": self.malha.centroid.tolist(),
            "bbox_min": self.malha.bounds[0].tolist(),
            "bbox_max": self.malha.bounds[1].tolist(),
        }

    def obter_dimensoes(self) -> Tuple[float, float, float]:
        """Retorna dimensões (largura, altura, profundidade) em mm."""
        if not self.carregada:
            return (0, 0, 0)

        min_bound = self.malha.bounds[0]
        max_bound = self.malha.bounds[1]

        return tuple((max_bound - min_bound).tolist())

    def obter_centroide(self) -> Tuple[float, float, float]:
        """Retorna coordenadas do centroide."""
        if not self.carregada:
            return (0, 0, 0)

        return tuple(self.malha.centroid.tolist())

    def normalizar(self) -> bool:
        """Centraliza modelo na origem."""
        if not self.carregada:
            return False

        try:
            self.malha.vertices -= self.malha.centroid
            return True
        except:
            return False

    def escalar(self, fator: float) -> bool:
        """Escalona modelo por um fator."""
        if not self.carregada:
            return False

        try:
            self.malha.vertices *= fator
            return True
        except:
            return False

    def rotacionar(self, eixo: str = "z", graus: float = 90) -> bool:
        """Rotaciona modelo."""
        if not self.carregada:
            return False

        try:
            angle_rad = np.radians(graus)

            if eixo.lower() == "x":
                matrix = trimesh.transformations.rotation_matrix(angle_rad, [1, 0, 0])
            elif eixo.lower() == "y":
                matrix = trimesh.transformations.rotation_matrix(angle_rad, [0, 1, 0])
            else:
                matrix = trimesh.transformations.rotation_matrix(angle_rad, [0, 0, 1])

            self.malha.apply_transform(matrix)
            return True
        except:
            return False

    def flipar(self, eixo: str = "z") -> bool:
        """Espelha modelo em um eixo."""
        if not self.carregada:
            return False

        try:
            if eixo.lower() == "x":
                self.malha.vertices[:, 0] *= -1
            elif eixo.lower() == "y":
                self.malha.vertices[:, 1] *= -1
            else:
                self.malha.vertices[:, 2] *= -1

            self.malha.vertices = self.malha.vertices[self.malha.faces[:, ::-1]]
            return True
        except:
            return False

    def exportar_obj(self, caminho_saida: str) -> bool:
        """Exporta como OBJ para visualização."""
        if not self.carregada:
            return False

        try:
            self.malha.export(caminho_saida)
            return True
        except:
            return False

    def gerar_preview_ascii(self, largura: int = 50) -> str:
        """Gera preview ASCII simples."""
        if not self.carregada:
            return "Modelo não carregado"

        bounds = self.malha.bounds
        min_z = bounds[0][2]
        max_z = bounds[1][2]

        altura_pixels = int(largura * 0.6)
        preview = []

        for y in np.linspace(max_z, min_z, altura_pixels):
            linha = ""
            for x in np.linspace(bounds[0][0], bounds[1][0], largura):
                vertice_proximo = np.argmin(
                    np.linalg.norm(self.malha.vertices[:, :2] - [x, 0], axis=1)
                )
                dist_z = abs(self.malha.vertices[vertice_proximo, 2] - y)

                if dist_z < (max_z - min_z) / (altura_pixels * 2):
                    linha += "#"
                elif dist_z < (max_z - min_z) / (altura_pixels):
                    linha += "."
                else:
                    linha += " "

            preview.append(linha.rstrip())

        return "\n".join(preview)

    def analisar_imprimibilidade(self) -> dict:
        """Analisa se modelo é viável para impressão."""
        if not self.carregada:
            return {"viavel": False, "problemas": ["Modelo não carregado"]}

        problemas = []

        if not self.malha.is_watertight:
            problemas.append("Malha nao eh fechada (vazamentos)")

        volume = self.malha.volume
        if volume < 1:
            problemas.append("Volume muito pequeno (<1mm3)")

        area = self.malha.area
        if area < 10:
            problemas.append("Area superficial muito pequena")

        dimensoes = self.obter_dimensoes()
        if max(dimensoes) > 300:
            problemas.append("Modelo muito grande (>300mm)")

        if min(dimensoes) < 0.1:
            problemas.append("Espessura minima insuficiente (<0.1mm)")

        vertices_count = len(self.malha.vertices)
        if vertices_count > 1000000:
            problemas.append(f"Muitos vertices ({vertices_count}) - pode ser lento")

        return {
            "viavel": len(problemas) == 0,
            "problemas": problemas,
            "volume_mm3": float(volume),
            "area_mm2": float(area),
            "dimensoes_mm": dimensoes,
            "vertices": vertices_count,
            "faces": len(self.malha.faces)
        }
