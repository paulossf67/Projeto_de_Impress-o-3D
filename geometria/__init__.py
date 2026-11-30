"""Módulo de geometria paramétrica para impressão 3D."""

from .engrenagens import Engrenagem, validar_engrenamento, calcular_distancia_centros
from .texto import Texto3D, criar_etiqueta_simples
from .relevo import RelevodeFoto, gerar_relevo_rapido

__all__ = [
    'Engrenagem',
    'validar_engrenamento',
    'calcular_distancia_centros',
    'Texto3D',
    'criar_etiqueta_simples',
    'RelevodeFoto',
    'gerar_relevo_rapido',
]
