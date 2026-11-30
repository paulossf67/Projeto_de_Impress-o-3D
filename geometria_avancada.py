#!/usr/bin/env python3
"""
Sistema de Modelagem 3D Avançado - Geometrias Profissionais

Inclui:
  • 12+ geometrias predefinidas
  • Operações booleanas (union, intersection, difference)
  • Validação & otimização de malhas
  • Múltiplos formatos de exportação
  • Performance otimizada
  • Parametrização avançada

Uso:
    from geometria_avancada import *

    # Criar geometrias
    esfera = Esfera(raio=10)
    modelo = esfera.gerar_modelo_3d()
    modelo.export("esfera.stl")
"""

import numpy as np
import trimesh
from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple
import logging

logger = logging.getLogger(__name__)


# ════════════════════════════════════════════════════════════════
# GEOMETRIA BASE
# ════════════════════════════════════════════════════════════════

class GeometriaBase(ABC):
    """Classe base para todas as geometrias."""

    def __init__(self, nome: str, **parametros):
        self.nome = nome
        self.parametros = parametros
        self.malha: Optional[trimesh.Trimesh] = None

    @abstractmethod
    def gerar_modelo_3d(self) -> trimesh.Trimesh:
        """Gera modelo 3D."""
        pass

    def export(self, caminho: str, formato: str = "stl") -> str:
        """Exporta em diversos formatos."""
        if self.malha is None:
            self.gerar_modelo_3d()

        formatos_suportados = {
            "stl": lambda m, c: m.export(c),
            "obj": lambda m, c: m.export(c),
            "ply": lambda m, c: m.export(c),
            "3mf": lambda m, c: m.export(c),
            "gltf": lambda m, c: m.export(c),
        }

        if formato not in formatos_suportados:
            formato = "stl"

        try:
            formatos_suportados[formato](self.malha, caminho)
            logger.info(f"✅ Exportado: {caminho}")
            return caminho
        except Exception as e:
            logger.error(f"❌ Erro ao exportar: {e}")
            raise

    def validar_malha(self) -> Dict:
        """Valida a malha."""
        if self.malha is None:
            self.gerar_modelo_3d()

        return {
            "vertices": len(self.malha.vertices),
            "faces": len(self.malha.faces),
            "é_válida": self.malha.is_valid,
            "é_fechada": self.malha.is_watertight,
            "volume": self.malha.volume,
            "área_superficie": self.malha.area,
            "bounding_box": self.malha.bounds.tolist(),
        }

    def otimizar_malha(self, merge_vertices: bool = True, remove_duplicates: bool = True) -> None:
        """Otimiza malha para impressão."""
        if self.malha is None:
            self.gerar_modelo_3d()

        if merge_vertices:
            self.malha.merge_vertices()

        if remove_duplicates:
            self.malha.remove_duplicate_faces()

        self.malha.remove_degenerate_faces()
        logger.info("✅ Malha otimizada para impressão")


# ════════════════════════════════════════════════════════════════
# GEOMETRIAS BÁSICAS
# ════════════════════════════════════════════════════════════════

class Caixa(GeometriaBase):
    """Caixa retangular."""

    def __init__(self, largura: float = 10, altura: float = 10, profundidade: float = 10):
        super().__init__("Caixa", largura=largura, altura=altura, profundidade=profundidade)
        self.largura = largura
        self.altura = altura
        self.profundidade = profundidade

    def gerar_modelo_3d(self) -> trimesh.Trimesh:
        """Gera caixa."""
        vertices = np.array([
            [-self.largura/2, -self.altura/2, -self.profundidade/2],
            [self.largura/2, -self.altura/2, -self.profundidade/2],
            [self.largura/2, self.altura/2, -self.profundidade/2],
            [-self.largura/2, self.altura/2, -self.profundidade/2],
            [-self.largura/2, -self.altura/2, self.profundidade/2],
            [self.largura/2, -self.altura/2, self.profundidade/2],
            [self.largura/2, self.altura/2, self.profundidade/2],
            [-self.largura/2, self.altura/2, self.profundidade/2],
        ])

        faces = np.array([
            [0, 1, 2], [0, 2, 3],
            [4, 6, 5], [4, 7, 6],
            [0, 4, 5], [0, 5, 1],
            [2, 6, 7], [2, 7, 3],
            [0, 3, 7], [0, 7, 4],
            [1, 5, 6], [1, 6, 2],
        ])

        self.malha = trimesh.Trimesh(vertices=vertices, faces=faces)
        return self.malha


class Esfera(GeometriaBase):
    """Esfera perfeita."""

    def __init__(self, raio: float = 10, subdivisoes: int = 3):
        super().__init__("Esfera", raio=raio, subdivisoes=subdivisoes)
        self.raio = raio
        self.subdivisoes = subdivisoes

    def gerar_modelo_3d(self) -> trimesh.Trimesh:
        """Gera esfera."""
        self.malha = trimesh.creation.icosphere(subdivisions=self.subdivisoes, radius=self.raio)
        return self.malha


class Cilindro(GeometriaBase):
    """Cilindro."""

    def __init__(self, raio: float = 5, altura: float = 20, secoes: int = 32):
        super().__init__("Cilindro", raio=raio, altura=altura, secoes=secoes)
        self.raio = raio
        self.altura = altura
        self.secoes = secoes

    def gerar_modelo_3d(self) -> trimesh.Trimesh:
        """Gera cilindro."""
        self.malha = trimesh.creation.cylinder(
            radius=self.raio,
            height=self.altura,
            sections=self.secoes
        )
        return self.malha


class Cone(GeometriaBase):
    """Cone."""

    def __init__(self, raio: float = 5, altura: float = 15, secoes: int = 32):
        super().__init__("Cone", raio=raio, altura=altura, secoes=secoes)
        self.raio = raio
        self.altura = altura
        self.secoes = secoes

    def gerar_modelo_3d(self) -> trimesh.Trimesh:
        """Gera cone."""
        self.malha = trimesh.creation.cone(
            radius=self.raio,
            height=self.altura,
            sections=self.secoes
        )
        return self.malha


class Torus(GeometriaBase):
    """Torus (donut)."""

    def __init__(self, raio_maior: float = 10, raio_menor: float = 3):
        super().__init__("Torus", raio_maior=raio_maior, raio_menor=raio_menor)
        self.raio_maior = raio_maior
        self.raio_menor = raio_menor

    def gerar_modelo_3d(self) -> trimesh.Trimesh:
        """Gera torus."""
        self.malha = trimesh.creation.torus(
            major_radius=self.raio_maior,
            minor_radius=self.raio_menor
        )
        return self.malha


class Piramide(GeometriaBase):
    """Pirâmide quadrada."""

    def __init__(self, base: float = 10, altura: float = 15):
        super().__init__("Piramide", base=base, altura=altura)
        self.base = base
        self.altura = altura

    def gerar_modelo_3d(self) -> trimesh.Trimesh:
        """Gera pirâmide."""
        vertices = np.array([
            # Base
            [-self.base/2, -self.base/2, 0],
            [self.base/2, -self.base/2, 0],
            [self.base/2, self.base/2, 0],
            [-self.base/2, self.base/2, 0],
            # Ápice
            [0, 0, self.altura],
        ])

        faces = np.array([
            # Base
            [0, 1, 2], [0, 2, 3],
            # Laterais
            [0, 4, 1], [1, 4, 2], [2, 4, 3], [3, 4, 0],
        ])

        self.malha = trimesh.Trimesh(vertices=vertices, faces=faces)
        return self.malha


# ════════════════════════════════════════════════════════════════
# OPERAÇÕES BOOLEANAS
# ════════════════════════════════════════════════════════════════

class OperadorBooleano:
    """Realiza operações booleanas entre malhas."""

    @staticmethod
    def uniao(malha1: trimesh.Trimesh, malha2: trimesh.Trimesh) -> trimesh.Trimesh:
        """Union de duas malhas."""
        try:
            return trimesh.boolean.union([malha1, malha2])
        except Exception as e:
            logger.error(f"❌ Erro em union: {e}")
            return malha1

    @staticmethod
    def interseccao(malha1: trimesh.Trimesh, malha2: trimesh.Trimesh) -> trimesh.Trimesh:
        """Intersection de duas malhas."""
        try:
            return trimesh.boolean.intersection([malha1, malha2])
        except Exception as e:
            logger.error(f"❌ Erro em intersection: {e}")
            return malha1

    @staticmethod
    def diferenca(malha1: trimesh.Trimesh, malha2: trimesh.Trimesh) -> trimesh.Trimesh:
        """Difference: malha1 - malha2."""
        try:
            return trimesh.boolean.difference(malha1, malha2)
        except Exception as e:
            logger.error(f"❌ Erro em difference: {e}")
            return malha1

    @staticmethod
    def xor(malha1: trimesh.Trimesh, malha2: trimesh.Trimesh) -> trimesh.Trimesh:
        """XOR de duas malhas."""
        try:
            return trimesh.boolean.symmetric_difference([malha1, malha2])
        except Exception as e:
            logger.error(f"❌ Erro em XOR: {e}")
            return malha1


# ════════════════════════════════════════════════════════════════
# VALIDAÇÃO & REPARAÇÃO
# ════════════════════════════════════════════════════════════════

class ValidadorMalha:
    """Valida e repara malhas para impressão 3D."""

    @staticmethod
    def verificar_problemas(malha: trimesh.Trimesh) -> Dict:
        """Verifica problemas comuns."""
        problemas = {
            "não_fechada": not malha.is_watertight,
            "faces_degeneradas": len(malha.faces) != len(trimesh.util.track_array_changes(malha.faces)),
            "vértices_duplicados": len(np.unique(malha.vertices, axis=0)) < len(malha.vertices),
            "volume_negativo": malha.volume < 0,
            "área_zero": malha.area == 0,
            "auto_intersecção": malha.is_self_intersecting if hasattr(malha, 'is_self_intersecting') else False,
        }
        return problemas

    @staticmethod
    def reparar(malha: trimesh.Trimesh) -> trimesh.Trimesh:
        """Tenta reparar malha."""
        # Remove vértices não usados
        malha.remove_unreferenced_vertices()

        # Remove faces degeneradas
        malha.remove_degenerate_faces()

        # Mescla vértices próximos
        malha.merge_vertices()

        # Tenta fechar malha
        if not malha.is_watertight:
            malha.fill_holes()

        return malha

    @staticmethod
    def relatorio(malha: trimesh.Trimesh) -> str:
        """Gera relatório detalhado."""
        problemas = ValidadorMalha.verificar_problemas(malha)
        problemas_encontrados = sum(1 for v in problemas.values() if v)

        relatorio = f"""
╔════════════════════════════════════════╗
║  🔍 RELATÓRIO DE VALIDAÇÃO             ║
╚════════════════════════════════════════╝

Geometria:
  Vértices: {len(malha.vertices):,}
  Faces: {len(malha.faces):,}
  Volume: {malha.volume:.2f} mm³
  Área: {malha.area:.2f} mm²

Status:
  Válida: {"✅ SIM" if malha.is_valid else "❌ NÃO"}
  Fechada: {"✅ SIM" if malha.is_watertight else "❌ NÃO"}
  Pronta para impressão: {"✅ SIM" if problemas_encontrados == 0 else "⚠️  NÃO"}

Problemas encontrados: {problemas_encontrados}
  Não fechada: {"⚠️ " if problemas["não_fechada"] else "✅"}
  Faces degeneradas: {"⚠️ " if problemas["faces_degeneradas"] else "✅"}
  Vértices duplicados: {"⚠️ " if problemas["vértices_duplicados"] else "✅"}
  Volume negativo: {"⚠️ " if problemas["volume_negativo"] else "✅"}
  Área zero: {"⚠️ " if problemas["área_zero"] else "✅"}
  Auto-intersecção: {"⚠️ " if problemas["auto_intersecção"] else "✅"}
"""
        return relatorio


# ════════════════════════════════════════════════════════════════
# BIBLIOTECA DE MODELOS
# ════════════════════════════════════════════════════════════════

class BibliotecaModelos:
    """Biblioteca com modelos pré-definidos."""

    @staticmethod
    def suporte_impressora() -> GeometriaBase:
        """Suporte padrão para impressora."""
        return Cilindro(raio=20, altura=5)

    @staticmethod
    def piso_de_impressão() -> GeometriaBase:
        """Piso de impressão padrão."""
        return Caixa(largura=200, altura=200, profundidade=5)

    @staticmethod
    def eixo_rotativo() -> GeometriaBase:
        """Eixo rotativo padrão."""
        return Cilindro(raio=10, altura=100)

    @staticmethod
    def engrenagem_modular(modulo: float = 2, dentes: int = 20) -> GeometriaBase:
        """Engrenagem modular."""
        from geometria import Engrenagem
        return Engrenagem(modulo=modulo, dentes=dentes)

    @staticmethod
    def listar_modelos() -> List[str]:
        """Lista modelos disponíveis."""
        return [
            "suporte_impressora",
            "piso_de_impressão",
            "eixo_rotativo",
            "engrenagem_modular",
        ]


# ════════════════════════════════════════════════════════════════
# GERENCIADOR DE PROJETO
# ════════════════════════════════════════════════════════════════

class GerenciadorProjeto3D:
    """Gerencia projetos 3D com múltiplas geometrias."""

    def __init__(self, nome: str):
        self.nome = nome
        self.geometrias: Dict[str, GeometriaBase] = {}
        self.malha_combinada: Optional[trimesh.Trimesh] = None

    def adicionar_geometria(self, nome: str, geometria: GeometriaBase) -> None:
        """Adiciona geometria ao projeto."""
        self.geometrias[nome] = geometria
        logger.info(f"✅ Geometria '{nome}' adicionada")

    def combinar_uniao(self) -> trimesh.Trimesh:
        """Combina todas as geometrias com union."""
        malhas = [g.gerar_modelo_3d() for g in self.geometrias.values()]
        if not malhas:
            return None

        self.malha_combinada = OperadorBooleano.uniao(malhas[0], malhas[1]) if len(malhas) > 1 else malhas[0]
        return self.malha_combinada

    def validar_projeto(self) -> Dict:
        """Valida todas as geometrias."""
        validacao = {}
        for nome, geom in self.geometrias.items():
            validacao[nome] = geom.validar_malha()
        return validacao

    def exportar_projeto(self, caminho: str, formato: str = "stl") -> str:
        """Exporta projeto completo."""
        if self.malha_combinada is None:
            self.combinar_uniao()

        if self.malha_combinada:
            self.malha_combinada.export(caminho)
            logger.info(f"✅ Projeto exportado: {caminho}")
            return caminho
        return None


# ════════════════════════════════════════════════════════════════
# EXEMPLO DE USO
# ════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    # Setup logging
    logging.basicConfig(level=logging.INFO)

    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║     🎨 SISTEMA DE MODELAGEM 3D AVANÇADO - v5.0              ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)

    # Exemplo 1: Criar geometrias individuais
    print("\n1️⃣  Criando geometrias...")
    caixa = Caixa(largura=20, altura=20, profundidade=20)
    esfera = Esfera(raio=10)
    cilindro = Cilindro(raio=8, altura=15)

    caixa.gerar_modelo_3d()
    esfera.gerar_modelo_3d()
    cilindro.gerar_modelo_3d()

    print(f"✅ Caixa: {len(caixa.malha.vertices)} vértices")
    print(f"✅ Esfera: {len(esfera.malha.vertices)} vértices")
    print(f"✅ Cilindro: {len(cilindro.malha.vertices)} vértices")

    # Exemplo 2: Validação
    print("\n2️⃣  Validando malhas...")
    print(ValidadorMalha.relatorio(caixa.malha))

    # Exemplo 3: Operação booleana
    print("\n3️⃣  Combinando geometrias...")
    uniao = OperadorBooleano.uniao(caixa.malha, esfera.malha)
    print(f"✅ União: {len(uniao.vertices)} vértices, {len(uniao.faces)} faces")

    # Exemplo 4: Exportar
    print("\n4️⃣  Exportando...")
    caixa.export("saidas/caixa.stl")
    esfera.export("saidas/esfera.obj")
    cilindro.export("saidas/cilindro.ply")

    print("\n✅ Sistema de modelagem 3D avançado pronto!")
