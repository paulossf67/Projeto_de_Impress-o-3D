"""
Módulo para operações em malhas 3D.

Validação, reparo, transformação e otimização de malhas.
"""

import trimesh
import numpy as np
from pathlib import Path


class ManipuladorMalha:
    """Manipula e valida malhas 3D."""

    def __init__(self, malha):
        """
        Args:
            malha: trimesh.Trimesh ou caminho para arquivo STL/OBJ
        """
        if isinstance(malha, str) or isinstance(malha, Path):
            self.malha = trimesh.load(malha)
        else:
            self.malha = malha

    def validar_malha(self):
        """
        Valida integridade da malha.

        Retorna:
            dict com informações de validação
        """
        validacao = {
            "vertices": len(self.malha.vertices),
            "faces": len(self.malha.faces),
            "é_fechada": self.malha.is_watertight,
            "volume": self.malha.volume if self.malha.is_watertight else None,
            "área_superfície": float(self.malha.area),
            "centroide": self.malha.centroid.tolist(),
            "problemas": []
        }

        if not self.malha.is_watertight:
            validacao["problemas"].append("Malha não está fechada (vazamentos)")

        if len(self.malha.faces) == 0:
            validacao["problemas"].append("Malha sem faces")

        # Detecta faces degeneradas
        faces_degeneradas = self.malha.facets_area < 1e-9
        if np.any(faces_degeneradas):
            validacao["problemas"].append(
                f"{np.sum(faces_degeneradas)} faces degeneradas detectadas"
            )

        return validacao

    def remover_faces_degeneradas(self):
        """Remove faces com área praticamente zero."""
        faces_validas = self.malha.facets_area > 1e-9
        self.malha.update_faces(faces_validas)
        self.malha.remove_degenerate_faces()
        return self

    def remover_faces_duplicadas(self):
        """Remove faces exatamente duplicadas."""
        self.malha.remove_duplicate_faces()
        return self

    def suavizar_malha(self, iteracoes=5, fator=0.5):
        """
        Suaviza a superfície usando média de vizinhos.

        Args:
            iteracoes: número de iterações de suavização
            fator: intensidade de suavização (0-1)

        Returns:
            Self para encadeamento
        """
        for _ in range(iteracoes):
            # Obtém vizinhos de cada vértice
            adjacencia = self.malha.vertex_neighbors

            novos_vertices = self.malha.vertices.copy()
            for i, vizinhos in enumerate(adjacencia):
                if len(vizinhos) > 0:
                    media = self.malha.vertices[vizinhos].mean(axis=0)
                    novos_vertices[i] += (media - novos_vertices[i]) * fator

            self.malha.vertices = novos_vertices

        return self

    def simplificar_malha(self, fator_reducao=0.5):
        """
        Reduz número de faces mantendo forma aproximada.

        Args:
            fator_reducao: fração de faces a manter (0-1)

        Returns:
            Self para encadeamento
        """
        num_faces_alvo = max(4, int(len(self.malha.faces) * fator_reducao))

        malha_simplificada = self.malha.simplify_mesh(
            target_count=num_faces_alvo,
            aggressiveness=7,
            verbose=False
        )
        self.malha = malha_simplificada
        return self

    def escalar(self, escala):
        """
        Escala a malha por um fator.

        Args:
            escala: fator de escala (número ou [x, y, z])

        Returns:
            Self para encadeamento
        """
        if isinstance(escala, (int, float)):
            self.malha.apply_scale(escala)
        else:
            # Escala não uniforme
            matriz_escala = np.diag([escala[0], escala[1], escala[2], 1])
            self.malha.apply_transform(matriz_escala)
        return self

    def rotacionar(self, eixo, graus):
        """
        Rotaciona a malha em torno de um eixo.

        Args:
            eixo: 'x', 'y' ou 'z'
            graus: ângulo em graus

        Returns:
            Self para encadeamento
        """
        angulo_rad = np.radians(graus)

        if eixo.lower() == 'x':
            matriz = trimesh.transformations.rotation_matrix(angulo_rad, [1, 0, 0])
        elif eixo.lower() == 'y':
            matriz = trimesh.transformations.rotation_matrix(angulo_rad, [0, 1, 0])
        elif eixo.lower() == 'z':
            matriz = trimesh.transformations.rotation_matrix(angulo_rad, [0, 0, 1])
        else:
            raise ValueError("Eixo deve ser 'x', 'y' ou 'z'")

        self.malha.apply_transform(matriz)
        return self

    def transladar(self, x, y, z):
        """
        Translada a malha no espaço.

        Args:
            x, y, z: deslocamentos em mm

        Returns:
            Self para encadeamento
        """
        self.malha.apply_translation([x, y, z])
        return self

    def centralizar(self):
        """Centraliza a malha na origem."""
        centroide = self.malha.centroid
        self.malha.apply_translation(-centroide)
        return self

    def alinhar_z(self):
        """Alinha a malha com o eixo Z (encosta na base)."""
        z_min = self.malha.vertices[:, 2].min()
        self.malha.apply_translation([0, 0, -z_min])
        return self

    def gerar_suportes_simples(self, angulo_maximo=45):
        """
        Detecta regiões que podem precisar suporte.

        Faces com normal muito inclinada precisam de suporte em FDM.

        Args:
            angulo_maximo: ângulo máximo em relação a Z (graus)

        Returns:
            Índices de faces que precisam suporte
        """
        normais = self.malha.face_normals

        # Calcula ângulo com relação ao eixo Z
        angulos_z = np.degrees(np.arccos(np.clip(np.abs(normais[:, 2]), 0, 1)))

        # Faces que precisam suporte
        faces_com_suporte = angulos_z > angulo_maximo

        return np.where(faces_com_suporte)[0]

    def obter_info(self):
        """Retorna informações resumidas da malha."""
        return {
            "num_vertices": len(self.malha.vertices),
            "num_faces": len(self.malha.faces),
            "volume": float(self.malha.volume) if self.malha.is_watertight else None,
            "área": float(self.malha.area),
            "é_fechada": bool(self.malha.is_watertight),
        }

    def exportar(self, caminho_saida):
        """Exporta malha para arquivo STL, OBJ ou PLY."""
        self.malha.export(str(caminho_saida))
        return self


def reparar_malha_simples(caminho_entrada, caminho_saida=None):
    """
    Função auxiliar para reparar malha com passos comuns.

    Args:
        caminho_entrada: caminho do STL original
        caminho_saida: caminho para salvar (default: original com "_reparado")

    Returns:
        ManipuladorMalha com malha reparada
    """
    if caminho_saida is None:
        path = Path(caminho_entrada)
        caminho_saida = path.parent / f"{path.stem}_reparado.stl"

    manipulador = ManipuladorMalha(caminho_entrada)

    print("Validando malha original...")
    validacao = manipulador.validar_malha()
    print(f"  Vértices: {validacao['vertices']}")
    print(f"  Faces: {validacao['faces']}")
    print(f"  É válida: {validacao['é_válida']}")

    if validacao["problemas"]:
        print("Problemas detectados:")
        for problema in validacao["problemas"]:
            print(f"  - {problema}")

    # Passos de reparo
    print("\nAplicando reparos...")
    manipulador.remover_faces_degeneradas()
    manipulador.remover_faces_duplicadas()

    # Valida novamente
    validacao_final = manipulador.validar_malha()
    print(f"Após reparos: {validacao_final['num_faces']} faces válidas")

    # Exporta
    manipulador.exportar(caminho_saida)
    print(f"Salvo em: {caminho_saida}")

    return manipulador
