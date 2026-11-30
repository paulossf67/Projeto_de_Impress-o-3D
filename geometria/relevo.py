"""
Módulo para conversão de fotos em modelos 3D (lithophane, heightmap).

Converte uma imagem 2D em uma malha 3D onde a altura é proporcional à luminosidade.
"""

import numpy as np
from PIL import Image
import trimesh
from pathlib import Path


class RelevodeFoto:
    """Converte foto em relevo 3D."""

    def __init__(self, caminho_imagem, escala_altura=10, resolucao=100):
        """
        Args:
            caminho_imagem: caminho da imagem (PNG, JPG)
            escala_altura: altura máxima do relevo em mm
            resolucao: número de vértices por lado (maior = mais detalhes mas mais pesado)
        """
        self.caminho_imagem = Path(caminho_imagem)
        self.escala_altura = escala_altura
        self.resolucao = resolucao

        if not self.caminho_imagem.exists():
            raise FileNotFoundError(f"Imagem não encontrada: {caminho_imagem}")

        # Carrega e processa imagem
        self.imagem = Image.open(self.caminho_imagem).convert('L')
        self.imagem = self.imagem.resize((resolucao, resolucao), Image.Resampling.LANCZOS)
        self.dados_grayscale = np.array(self.imagem, dtype=np.float32) / 255.0

    def gerar_mapa_altura(self):
        """
        Cria matriz de altura a partir da imagem.

        Luminosidade (0-1) é mapeada para altura (0-escala_altura).

        Returns:
            array 2D de alturas em mm
        """
        # Inverte: pixels escuros ficam altos (efeito lithophane)
        mapa_altura = (1.0 - self.dados_grayscale) * self.escala_altura
        return mapa_altura

    def gerar_malha_gridz(self):
        """
        Gera malha 3D usando Grid de altura.

        Returns:
            trimesh.Trimesh com a geometria
        """
        mapa_altura = self.gerar_mapa_altura()

        # Cria grid X, Y
        tamanho_base = 100  # mm
        x = np.linspace(0, tamanho_base, self.resolucao)
        y = np.linspace(0, tamanho_base, self.resolucao)
        X, Y = np.meshgrid(x, y)

        # Z é o mapa de altura
        Z = mapa_altura

        # Converte para vértices
        vertices = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])

        # Gera faces (triângulos)
        faces = []
        for i in range(self.resolucao - 1):
            for j in range(self.resolucao - 1):
                # Índices dos vértices
                v0 = i * self.resolucao + j
                v1 = i * self.resolucao + (j + 1)
                v2 = (i + 1) * self.resolucao + j
                v3 = (i + 1) * self.resolucao + (j + 1)

                # Dois triângulos por célula
                faces.append([v0, v1, v2])
                faces.append([v1, v3, v2])

        faces = np.array(faces, dtype=np.uint32)

        # Cria malha
        malha = trimesh.Trimesh(vertices=vertices, faces=faces)
        malha.remove_duplicate_faces()
        malha.remove_degenerate_faces()

        return malha

    def gerar_lithophane(self, espessura_base=2):
        """
        Gera lithophane: relevo com base sólida.

        Lithophane é quando você segura contra luz e a imagem aparece.
        Mais claro (pixels) = mais espesso = menos luz passa.

        Args:
            espessura_base: espessura mínima em mm

        Returns:
            trimesh.Trimesh com lithophane sólido
        """
        mapa_altura = self.gerar_mapa_altura()

        # Mapa de altura para lithophane: inverte novamente
        # Escuro (0) = fino = passa luz
        # Claro (1) = espesso = bloqueia luz
        mapa_lithophane = self.dados_grayscale * (self.escala_altura - espessura_base) + espessura_base

        # Cria grid
        tamanho_base = 100
        x = np.linspace(0, tamanho_base, self.resolucao)
        y = np.linspace(0, tamanho_base, self.resolucao)
        X, Y = np.meshgrid(x, y)
        Z = mapa_lithophane

        # Vértices da superfície superior
        vertices_topo = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])

        # Vértices da base
        Z_base = np.ones_like(X) * espessura_base
        vertices_base = np.column_stack([X.ravel(), Y.ravel(), Z_base.ravel()])

        # Combina todos os vértices
        vertices = np.vstack([vertices_topo, vertices_base])

        # Cria faces para a superfície superior
        faces = []
        num_verts_por_camada = self.resolucao * self.resolucao

        for i in range(self.resolucao - 1):
            for j in range(self.resolucao - 1):
                v0_topo = i * self.resolucao + j
                v1_topo = i * self.resolucao + (j + 1)
                v2_topo = (i + 1) * self.resolucao + j
                v3_topo = (i + 1) * self.resolucao + (j + 1)

                # Superfície superior
                faces.append([v0_topo, v2_topo, v1_topo])
                faces.append([v1_topo, v2_topo, v3_topo])

                # Superfície base (invertida para normal apontar para baixo)
                v0_base = v0_topo + num_verts_por_camada
                v1_base = v1_topo + num_verts_por_camada
                v2_base = v2_topo + num_verts_por_camada
                v3_base = v3_topo + num_verts_por_camada

                faces.append([v0_base, v1_base, v2_base])
                faces.append([v1_base, v3_base, v2_base])

        faces = np.array(faces, dtype=np.uint32)

        malha = trimesh.Trimesh(vertices=vertices, faces=faces)
        malha.remove_duplicate_faces()
        malha.remove_degenerate_faces()

        return malha

    def simplificar_malha(self, malha, fator_reducao=0.5):
        """
        Reduz número de triângulos mantendo forma.

        Args:
            malha: trimesh.Trimesh
            fator_reducao: fração de triângulos a manter (0-1)

        Returns:
            Malha simplificada
        """
        num_triangulos_alvo = int(len(malha.faces) * fator_reducao)
        malha_simplificada = malha.simplify_mesh(
            target_count=num_triangulos_alvo,
            aggressiveness=7
        )
        return malha_simplificada


def gerar_relevo_rapido(caminho_imagem, tipo="lithophane", saida_stl=None):
    """
    Função auxiliar para gerar relevo rapidamente.

    Args:
        caminho_imagem: caminho da imagem
        tipo: "lithophane" ou "heightmap"
        saida_stl: caminho para salvar STL (opcional)

    Returns:
        trimesh.Trimesh
    """
    relevo = RelevodeFoto(caminho_imagem, resolucao=150)

    if tipo == "lithophane":
        malha = relevo.gerar_lithophane()
    else:
        malha = relevo.gerar_malha_gridz()

    # Simplifica para reduzir tamanho de arquivo
    malha_simplificada = relevo.simplificar_malha(malha, fator_reducao=0.6)

    if saida_stl:
        malha_simplificada.export(saida_stl)
        print(f"STL exportado: {saida_stl}")

    return malha_simplificada
