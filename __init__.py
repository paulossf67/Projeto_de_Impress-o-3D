"""
Sistema de Impressão 3D em Python

Converte fotos, texto e parâmetros técnicos em modelos 3D
prontos para impressão em impressoras FDM.

Módulos principais:
- geometria: geração de formas (engrenagens, texto, relevo)
- malha: manipulação e validação de geometrias
- interface: CLI para operações rápidas

Exemplo de uso:
    from geometria import Engrenagem

    eng = Engrenagem(modulo=2.0, num_dentes=20)
    modelo = eng.gerar_modelo_3d()
    modelo.save('engrenagem.stl')
"""

__version__ = "1.0.0"
__author__ = "Paulo Sergio"

from geometria import (
    Engrenagem,
    Texto3D,
    RelevodeFoto,
)

from malha import (
    ManipuladorMalha,
    ExportadorMalha,
)

__all__ = [
    'Engrenagem',
    'Texto3D',
    'RelevodeFoto',
    'ManipuladorMalha',
    'ExportadorMalha',
]
