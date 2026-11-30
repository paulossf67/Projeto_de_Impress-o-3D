"""
Módulo para exportação de malhas em diferentes formatos.

Suporta STL, OBJ, PLY e outros formatos comuns para impressão 3D.
"""

import trimesh
from pathlib import Path
import json


class ExportadorMalha:
    """Exporta malhas em diferentes formatos."""

    FORMATOS_SUPORTADOS = {
        'stl': 'STL (ASCII ou binário)',
        'obj': 'Wavefront OBJ',
        'ply': 'Polygon File Format',
        '3mf': 'Microsoft 3D Manufacturing Format',
    }

    @staticmethod
    def exportar_stl(malha, caminho_saida, binario=True):
        """
        Exporta para STL.

        Args:
            malha: trimesh.Trimesh
            caminho_saida: caminho do arquivo
            binario: se True, STL binário (menor); se False, ASCII (legível)

        Returns:
            Caminho do arquivo salvo
        """
        malha.export(str(caminho_saida), file_type='stl_ascii' if not binario else 'stl')
        return caminho_saida

    @staticmethod
    def exportar_obj(malha, caminho_saida):
        """
        Exporta para OBJ (formato com material separado).

        Args:
            malha: trimesh.Trimesh
            caminho_saida: caminho do arquivo

        Returns:
            Caminho do arquivo salvo
        """
        malha.export(str(caminho_saida), file_type='obj')
        return caminho_saida

    @staticmethod
    def exportar_ply(malha, caminho_saida):
        """
        Exporta para PLY.

        Args:
            malha: trimesh.Trimesh
            caminho_saida: caminho do arquivo

        Returns:
            Caminho do arquivo salvo
        """
        malha.export(str(caminho_saida), file_type='ply')
        return caminho_saida

    @staticmethod
    def exportar_automatico(malha, caminho_saida):
        """
        Detecta formato pela extensão e exporta automaticamente.

        Args:
            malha: trimesh.Trimesh
            caminho_saida: caminho do arquivo

        Returns:
            Caminho do arquivo salvo
        """
        extensao = Path(caminho_saida).suffix.lower().strip('.')
        malha.export(str(caminho_saida))
        return caminho_saida

    @staticmethod
    def gerar_relatorio_exportacao(malha, caminho_saida):
        """
        Gera relatório JSON com informações do arquivo exportado.

        Args:
            malha: trimesh.Trimesh
            caminho_saida: caminho base (sem extensão)

        Returns:
            Caminho do relatório JSON
        """
        relatorio = {
            "arquivo": str(caminho_saida),
            "timestamp": str(Path(caminho_saida).stat().st_mtime),
            "geometria": {
                "num_vertices": len(malha.vertices),
                "num_faces": len(malha.faces),
                "volume_mm3": float(malha.volume) if malha.is_watertight else None,
                "area_mm2": float(malha.area),
                "centroide": malha.centroid.tolist(),
            },
            "validacao": {
                "é_válida": bool(malha.is_valid),
                "é_fechada": bool(malha.is_watertight),
            },
            "dimensoes": {
                "x_min": float(malha.vertices[:, 0].min()),
                "x_max": float(malha.vertices[:, 0].max()),
                "y_min": float(malha.vertices[:, 1].min()),
                "y_max": float(malha.vertices[:, 1].max()),
                "z_min": float(malha.vertices[:, 2].min()),
                "z_max": float(malha.vertices[:, 2].max()),
            }
        }

        caminho_json = Path(str(caminho_saida).split('.')[0] + "_info.json")
        with open(caminho_json, 'w') as f:
            json.dump(relatorio, f, indent=2)

        return caminho_json


def exportar_em_lote(lista_malhas, diretorio_saida, prefixo="modelo"):
    """
    Exporta múltiplas malhas para um diretório.

    Args:
        lista_malhas: lista de trimesh.Trimesh ou (nome, malha) tuples
        diretorio_saida: diretório para salvar
        prefixo: prefixo para nomes de arquivo

    Returns:
        Lista de caminhos dos arquivos exportados
    """
    diretorio = Path(diretorio_saida)
    diretorio.mkdir(parents=True, exist_ok=True)

    caminhos = []
    for i, item in enumerate(lista_malhas):
        if isinstance(item, tuple):
            nome, malha = item
        else:
            nome = f"{prefixo}_{i:03d}"
            malha = item

        caminho = diretorio / f"{nome}.stl"
        ExportadorMalha.exportar_stl(malha, caminho)
        caminhos.append(caminho)
        print(f"Exportado: {caminho}")

    return caminhos


def obter_tamanho_arquivo_estimado(malha, formato='stl'):
    """
    Estima tamanho do arquivo após exportação.

    Args:
        malha: trimesh.Trimesh
        formato: 'stl', 'obj', 'ply'

    Returns:
        Tamanho estimado em MB
    """
    num_faces = len(malha.faces)

    # Aproximações baseadas no formato
    if formato == 'stl':
        # Cada face = 84 bytes (cabeçalho) + 50 bytes (normal, vértices, atributo)
        bytes_estimados = 84 + num_faces * 50
    elif formato == 'obj':
        # Vértices + faces, com overhead de texto
        bytes_estimados = len(malha.vertices) * 32 + num_faces * 24
    elif formato == 'ply':
        # Similar ao OBJ mas com overhead de header
        bytes_estimados = len(malha.vertices) * 32 + num_faces * 24 + 500
    else:
        bytes_estimados = 0

    return bytes_estimados / (1024 * 1024)


def validar_importacao(caminho_arquivo):
    """
    Carrega e valida um arquivo STL/OBJ/PLY.

    Args:
        caminho_arquivo: caminho do arquivo

    Returns:
        Dicionário com informações de validação
    """
    try:
        malha = trimesh.load(caminho_arquivo)

        return {
            "sucesso": True,
            "arquivo": str(caminho_arquivo),
            "formato": Path(caminho_arquivo).suffix,
            "num_vertices": len(malha.vertices),
            "num_faces": len(malha.faces),
            "é_válida": bool(malha.is_valid),
            "é_fechada": bool(malha.is_watertight),
            "volume": float(malha.volume) if malha.is_watertight else None,
        }
    except Exception as e:
        return {
            "sucesso": False,
            "arquivo": str(caminho_arquivo),
            "erro": str(e)
        }
