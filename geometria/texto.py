"""
Mdulo para gerao de texto em 3D.

Converte texto em slido 3D extrudando glfos de fontes TrueType.
"""

import cadquery as cq
from pathlib import Path
import os


class Texto3D:
    """Gera texto em 3D a partir de fonte."""

    def __init__(self, texto, tamanho=20, altura=5, fonte=None):
        """
        Args:
            texto: string a ser convertida
            tamanho: tamanho da fonte em mm
            altura: altura de extruso em mm
            fonte: caminho da fonte TTF (None = usar padro do sistema)
        """
        self.texto = texto
        self.tamanho = tamanho
        self.altura = altura
        self.fonte = fonte

    def gerar_texto_3d(self):
        """
        Gera texto em 3D usando CadQuery.

        Returns:
            Objeto CadQuery com o texto extrudado
        """
        try:
            # CadQuery possui suporte direto para texto via fonte do sistema
            # Cria o texto e o extruda
            texto_obj = cq.Workplane("XY").text(
                self.texto,
                fontsize=self.tamanho,
                distance=self.altura,
                font="Arial",  # Usando Arial como padro
                kind="bold"
            )

            return texto_obj

        except Exception as e:
            print(f"Erro ao gerar texto: {e}")
            # Fallback: cria caixa simples como placeholder
            largura_estimada = len(self.texto) * self.tamanho * 0.6
            return cq.Workplane("XY").box(
                largura_estimada,
                self.tamanho * 1.2,
                self.altura
            )

    def gerar_em_relevo(self, profundidade_gravacao=2):
        """
        Gera texto em relevo (gravado/embossed).

        Args:
            profundidade_gravacao: profundidade da gravao em mm

        Returns:
            Objeto CadQuery com texto em relevo
        """
        try:
            texto_3d = self.gerar_texto_3d()

            # Cria uma base plana
            base = cq.Workplane("XY").box(
                len(self.texto) * self.tamanho * 0.7,
                self.tamanho * 1.5,
                profundidade_gravacao
            )

            # Remove o texto da base (efeito de gravao)
            resultado = base.cut(texto_3d)

            return resultado

        except Exception as e:
            print(f"Erro ao gerar relevo: {e}")
            return None

    def gerar_etiqueta(self, largura_base=100, altura_base=50,
                       profundidade_base=3, raio_canto=5):
        """
        Gera uma etiqueta/placa com texto gravado.

        Args:
            largura_base: largura da placa em mm
            altura_base: altura da placa em mm
            profundidade_base: espessura da placa em mm
            raio_canto: raio dos cantos arredondados em mm

        Returns:
            Objeto CadQuery com a etiqueta
        """
        try:
            # Cria base com cantos arredondados
            base = (cq.Workplane("XY")
                   .rect(largura_base, altura_base)
                   .extrude(profundidade_base)
                   .edges("|Z")
                   .fillet(raio_canto))

            # Adiciona texto gravado
            texto_relevo = self.gerar_em_relevo(profundidade_base - 1)

            if texto_relevo:
                # Reposiciona e corta o texto da base
                resultado = base.cut(texto_relevo)
                return resultado

            return base

        except Exception as e:
            print(f"Erro ao gerar etiqueta: {e}")
            return None


def criar_etiqueta_simples(texto, largura=80, altura=40, profundidade=2):
    """
    Funo auxiliar para criar uma etiqueta rpida.

    Args:
        texto: string a gravar
        largura: largura em mm
        altura: altura em mm
        profundidade: profundidade em mm

    Returns:
        Objeto CadQuery
    """
    obj_texto = Texto3D(texto, tamanho=14, altura=profundidade-0.5)
    return obj_texto.gerar_etiqueta(largura, altura, profundidade)
