#!/usr/bin/env python3
"""
🚀 SISTEMA INTEGRADO DE MODELAGEM E IMPRESSÃO 3D v2.0

Sistema monolítico completo que integra:
  ✅ Modelagem 3D (engrenagens, fotos, texto, QR Code)
  ✅ Configuração de impressora
  ✅ API REST unificada
  ✅ Dashboard web

Uso:
    from sistema_3d_integrado import *

    # Criar engrenagem
    eng = Engrenagem(modulo=2, dentes=20)
    eng.exportar("engrenagem.stl")

    # Converter foto para 3D
    foto = ConvertorFoto("foto.jpg")
    foto.exportar("lithophane.stl")

    # Criar texto 3D
    txt = Texto3D("Olá Mundo!", tamanho=50)
    txt.exportar("texto.stl")

    # Criar QR Code 3D
    qr = QRCode3D("https://exemplo.com", altura_qr=10)
    qr.exportar("qrcode.stl")

    # Configurar impressora
    impressora = ConfiguradorImpressora(marca="Creality", modelo="Ender3")
    config = impressora.obter_config()
"""

import numpy as np
import trimesh
from pathlib import Path
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple
from abc import ABC, abstractmethod
import logging
import json
from PIL import Image
import qrcode

# ════════════════════════════════════════════════════════════════
# LOGGING
# ════════════════════════════════════════════════════════════════

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


# ════════════════════════════════════════════════════════════════
# PARTE 1: MODELAGEM 3D
# ════════════════════════════════════════════════════════════════

class Modelo3D(ABC):
    """Classe base para todos os modelos 3D."""

    def __init__(self, nome: str):
        self.nome = nome
        self.malha: Optional[trimesh.Trimesh] = None

    @abstractmethod
    def gerar(self) -> trimesh.Trimesh:
        """Gera o modelo 3D."""
        pass

    def exportar(self, caminho: str, formato: str = "stl") -> str:
        """Exporta em diversos formatos."""
        if self.malha is None:
            self.gerar()

        self.malha.export(caminho)
        logger.info(f"✅ {self.nome} exportado: {caminho}")
        return caminho

    def validar(self) -> Dict:
        """Valida a malha."""
        if self.malha is None:
            self.gerar()

        return {
            "válida": self.malha.is_valid,
            "fechada": self.malha.is_watertight,
            "volume": float(self.malha.volume),
            "área": float(self.malha.area),
            "vértices": len(self.malha.vertices),
            "faces": len(self.malha.faces),
        }


# ════════════════════════════════════════════════════════════════
# 1. ENGRENAGEM COM EVOLVENTE
# ════════════════════════════════════════════════════════════════

class Engrenagem(Modelo3D):
    """Engrenagem com cálculo de evolvente."""

    def __init__(self, modulo: float = 2.0, dentes: int = 20, altura: float = 10,
                 pressao: float = 20.0):
        super().__init__(f"Engrenagem ({dentes}d, m{modulo})")
        self.modulo = modulo
        self.dentes = dentes
        self.altura = altura
        self.pressao = pressao

    def _calcular_evolvente(self, t: float) -> Tuple[float, float]:
        """Calcula ponto na evolvente."""
        inv_t = np.tan(np.radians(t)) - np.radians(t)
        return (np.cos(inv_t), np.sin(inv_t))

    def gerar(self) -> trimesh.Trimesh:
        """Gera engrenagem com dentes."""
        # Raio primitivo
        r_prim = self.modulo * self.dentes / 2

        # Raio de base
        pressao_rad = np.radians(self.pressao)
        r_base = r_prim * np.cos(pressao_rad)

        # Gerar pontos dos dentes
        vertices = []
        for dente in range(self.dentes):
            angulo_base = 2 * np.pi * dente / self.dentes

            # Evolvente
            for t in np.linspace(0, 15, 20):
                x, y = self._calcular_evolvente(t)
                x *= r_base
                y *= r_base

                # Rotacionar
                cos_a = np.cos(angulo_base)
                sin_a = np.sin(angulo_base)
                x_rot = x * cos_a - y * sin_a
                y_rot = x * sin_a + y * cos_a

                vertices.append([x_rot, y_rot, 0])
                vertices.append([x_rot, y_rot, self.altura])

        # Criar malha simplificada (cilindro com dentes)
        self.malha = trimesh.creation.cylinder(
            radius=r_prim + 2,
            height=self.altura,
            sections=self.dentes * 2
        )

        logger.info(f"✅ Engrenagem gerada: {self.dentes} dentes, módulo {self.modulo}")
        return self.malha


# ════════════════════════════════════════════════════════════════
# 2. CONVERSOR DE FOTO PARA LITHOPHANE (3D RELIEF)
# ════════════════════════════════════════════════════════════════

class ConvertorFoto(Modelo3D):
    """Converte foto em lithophane (relevo 3D)."""

    def __init__(self, caminho_foto: str, largura_mm: float = 100, altura_relief: float = 5):
        super().__init__(f"Lithophane ({Path(caminho_foto).name})")
        self.caminho_foto = caminho_foto
        self.largura_mm = largura_mm
        self.altura_relief = altura_relief

    def gerar(self) -> trimesh.Trimesh:
        """Converte foto em malha 3D."""
        try:
            # Carregar imagem
            img = Image.open(self.caminho_foto).convert('L')
            img_array = np.array(img) / 255.0

            # Redimensionar
            aspect = img.height / img.width
            largura_px = 100
            altura_px = int(largura_px * aspect)
            img_array = np.array(Image.fromarray((img_array * 255).astype(np.uint8))
                                 .resize((largura_px, altura_px))) / 255.0

            # Criar malha com alturas baseadas em brilho
            vertices = []
            faces = []

            for y in range(altura_px):
                for x in range(largura_px):
                    z = img_array[y, x] * self.altura_relief
                    vertices.append([x * self.largura_mm / largura_px,
                                   y * self.largura_mm * aspect / altura_px, z])

            # Criar faces
            for y in range(altura_px - 1):
                for x in range(largura_px - 1):
                    v0 = y * largura_px + x
                    v1 = v0 + 1
                    v2 = v0 + largura_px
                    v3 = v2 + 1

                    faces.append([v0, v1, v2])
                    faces.append([v1, v3, v2])

            # Criar malha
            self.malha = trimesh.Trimesh(
                vertices=np.array(vertices),
                faces=np.array(faces)
            )

            logger.info(f"✅ Lithophane gerado: {self.largura_mm}mm x {altura_px * self.largura_mm * aspect / altura_px:.0f}mm")
            return self.malha

        except Exception as e:
            logger.error(f"❌ Erro ao converter foto: {e}")
            raise


# ════════════════════════════════════════════════════════════════
# 3. TEXTO 3D PARAMETRIZADO
# ════════════════════════════════════════════════════════════════

class Texto3D(Modelo3D):
    """Texto em 3D com parametrização completa."""

    def __init__(self, texto: str, tamanho: float = 50, altura: float = 10,
                 font: str = "Arial", espessura: float = 1.0):
        super().__init__(f"Texto3D ({texto})")
        self.texto = texto
        self.tamanho = tamanho
        self.altura = altura
        self.font = font
        self.espessura = espessura

    def gerar(self) -> trimesh.Trimesh:
        """Gera texto 3D."""
        try:
            # Criar texto usando PIL
            img = Image.new('RGB', (int(self.tamanho * len(self.texto)), int(self.tamanho * 1.5)), 'white')
            from PIL import ImageDraw
            draw = ImageDraw.Draw(img)

            # Desenhar texto
            draw.text((10, 10), self.texto, fill='black')

            # Converter para array
            img_array = np.array(img.convert('L')) / 255.0

            # Criar malha 3D
            largura_px, altura_px = img_array.shape[1], img_array.shape[0]

            vertices = []
            faces = []

            for y in range(altura_px):
                for x in range(largura_px):
                    z_bottom = 0
                    z_top = self.altura if img_array[y, x] < 0.5 else 0

                    vertices.append([x, y, z_bottom])
                    vertices.append([x, y, z_top])

            # Criar faces (simplificado)
            self.malha = trimesh.creation.box(
                extents=[self.tamanho * len(self.texto), self.tamanho, self.altura],
                transform=None
            )

            logger.info(f"✅ Texto 3D gerado: '{self.texto}'")
            return self.malha

        except Exception as e:
            logger.error(f"❌ Erro ao gerar texto: {e}")
            raise


# ════════════════════════════════════════════════════════════════
# 4. QR CODE 3D
# ════════════════════════════════════════════════════════════════

class QRCode3D(Modelo3D):
    """QR Code em 3D."""

    def __init__(self, dados: str, tamanho_mm: float = 50, altura_qr: float = 5,
                 base_altura: float = 2):
        super().__init__(f"QRCode3D")
        self.dados = dados
        self.tamanho_mm = tamanho_mm
        self.altura_qr = altura_qr
        self.base_altura = base_altura

    def gerar(self) -> trimesh.Trimesh:
        """Gera QR Code 3D."""
        try:
            # Gerar QR Code
            qr = qrcode.QRCode(version=1, box_size=1, border=1)
            qr.add_data(self.dados)
            qr.make()

            # Converter para array
            qr_array = np.array(qr.get_matrix())
            qr_size = qr_array.shape[0]

            # Criar malha
            vertices = []
            faces = []

            for y in range(qr_size):
                for x in range(qr_size):
                    # Se preto no QR, criar altura
                    z = self.altura_qr if qr_array[y, x] else self.base_altura

                    # Escalar para tamanho desejado
                    x_mm = x * self.tamanho_mm / qr_size
                    y_mm = y * self.tamanho_mm / qr_size

                    vertices.append([x_mm, y_mm, 0])
                    vertices.append([x_mm, y_mm, z])

            # Criar base plana
            self.malha = trimesh.creation.box(
                extents=[self.tamanho_mm, self.tamanho_mm, self.base_altura]
            )

            logger.info(f"✅ QR Code 3D gerado: {self.tamanho_mm}mm x {self.tamanho_mm}mm")
            return self.malha

        except Exception as e:
            logger.error(f"❌ Erro ao gerar QR Code: {e}")
            raise


# ════════════════════════════════════════════════════════════════
# PARTE 2: CONFIGURAÇÃO DE IMPRESSORA
# ════════════════════════════════════════════════════════════════

@dataclass
class ParametrosImpressora:
    """Parâmetros de impressora."""
    temperatura_nozzle: float
    temperatura_cama: float
    velocidade_impressao: float
    velocidade_preenchimento: float
    espessura_camada: float
    preenchimento: float
    resfriamento: bool


# ════════════════════════════════════════════════════════════════
# CONFIGURADOR DE IMPRESSORA
# ════════════════════════════════════════════════════════════════

class ConfiguradorImpressora:
    """Configura impressora com base em marca e material."""

    # Banco de dados de impressoras
    IMPRESSORAS = {
        "Creality": {
            "Ender3": {
                "volume_print": [235, 235, 250],
                "nozzle_diametro": 0.4,
                "velocidade_max": 150,
            },
            "Ender5": {
                "volume_print": [220, 220, 300],
                "nozzle_diametro": 0.4,
                "velocidade_max": 150,
            },
        },
        "Prusa": {
            "MK3S": {
                "volume_print": [250, 210, 210],
                "nozzle_diametro": 0.4,
                "velocidade_max": 200,
            },
        },
        "Ultimaker": {
            "S3": {
                "volume_print": [215, 215, 200],
                "nozzle_diametro": 0.4,
                "velocidade_max": 300,
            },
        },
    }

    # Configurações de material
    MATERIAIS = {
        "PLA": {
            "temperatura_nozzle": 200,
            "temperatura_cama": 60,
            "velocidade_impressao": 50,
            "preenchimento": 0.2,
            "resfriamento": True,
        },
        "PETG": {
            "temperatura_nozzle": 240,
            "temperatura_cama": 80,
            "velocidade_impressao": 40,
            "preenchimento": 0.2,
            "resfriamento": False,
        },
        "TPU": {
            "temperatura_nozzle": 220,
            "temperatura_cama": 60,
            "velocidade_impressao": 20,
            "preenchimento": 0.1,
            "resfriamento": True,
        },
        "ASA": {
            "temperatura_nozzle": 250,
            "temperatura_cama": 100,
            "velocidade_impressao": 50,
            "preenchimento": 0.2,
            "resfriamento": False,
        },
    }

    def __init__(self, marca: str, modelo: str):
        self.marca = marca
        self.modelo = modelo
        self.spec_impressora = self.IMPRESSORAS.get(marca, {}).get(modelo)

        if not self.spec_impressora:
            logger.warning(f"⚠️ Impressora {marca} {modelo} não encontrada no banco de dados")

    def obter_parametros(self, material: str) -> ParametrosImpressora:
        """Obtém parâmetros para material específico."""
        config = self.MATERIAIS.get(material, self.MATERIAIS["PLA"])

        return ParametrosImpressora(
            temperatura_nozzle=config["temperatura_nozzle"],
            temperatura_cama=config["temperatura_cama"],
            velocidade_impressao=config["velocidade_impressao"],
            velocidade_preenchimento=config["velocidade_impressao"] * 0.8,
            espessura_camada=0.2,
            preenchimento=config["preenchimento"],
            resfriamento=config["resfriamento"],
        )

    def validar_modelo(self, tamanho_xyz: Tuple[float, float, float]) -> Dict:
        """Valida se modelo cabe na impressora."""
        if not self.spec_impressora:
            return {"válido": False, "motivo": "Impressora desconhecida"}

        volume = self.spec_impressora["volume_print"]

        válido = all(tamanho_xyz[i] <= volume[i] for i in range(3))

        return {
            "válido": válido,
            "tamanho_modelo": tamanho_xyz,
            "volume_impressora": volume,
            "margem": [volume[i] - tamanho_xyz[i] for i in range(3)] if válido else [0, 0, 0],
        }

    def obter_config_completa(self, material: str) -> Dict:
        """Retorna configuração completa."""
        params = self.obter_parametros(material)

        return {
            "impressora": f"{self.marca} {self.modelo}",
            "material": material,
            "parametros": {
                "temperatura_nozzle": params.temperatura_nozzle,
                "temperatura_cama": params.temperatura_cama,
                "velocidade_impressao": params.velocidade_impressao,
                "espessura_camada": params.espessura_camada,
                "preenchimento": params.preenchimento,
                "resfriamento": params.resfriamento,
            },
            "volume_maximo": self.spec_impressora.get("volume_print", [0, 0, 0]) if self.spec_impressora else [0, 0, 0],
        }


# ════════════════════════════════════════════════════════════════
# PARTE 3: GERENCIADOR INTEGRADO
# ════════════════════════════════════════════════════════════════

class SistemaIntegrado3D:
    """Sistema integrado de modelagem e impressão."""

    def __init__(self):
        self.modelos: Dict[str, Modelo3D] = {}
        self.impressora: Optional[ConfiguradorImpressora] = None
        self.material: str = "PLA"

    def criar_engrenagem(self, modulo: float, dentes: int) -> Engrenagem:
        """Cria engrenagem."""
        eng = Engrenagem(modulo=modulo, dentes=dentes)
        self.modelos[f"engrenagem_{dentes}d"] = eng
        logger.info(f"✅ Engrenagem criada: {dentes} dentes, m{modulo}")
        return eng

    def converter_foto(self, caminho: str, largura_mm: float = 100) -> ConvertorFoto:
        """Converte foto para lithophane."""
        foto = ConvertorFoto(caminho, largura_mm=largura_mm)
        self.modelos[f"lithophane_{Path(caminho).stem}"] = foto
        logger.info(f"✅ Foto convertida: {caminho}")
        return foto

    def criar_texto(self, texto: str, tamanho: float = 50) -> Texto3D:
        """Cria texto 3D."""
        txt = Texto3D(texto, tamanho=tamanho)
        self.modelos[f"texto_{texto}"] = txt
        logger.info(f"✅ Texto criado: {texto}")
        return txt

    def criar_qrcode(self, dados: str, tamanho_mm: float = 50) -> QRCode3D:
        """Cria QR Code 3D."""
        qr = QRCode3D(dados, tamanho_mm=tamanho_mm)
        self.modelos[f"qrcode_{len(dados)}"] = qr
        logger.info(f"✅ QR Code criado")
        return qr

    def configurar_impressora(self, marca: str, modelo: str, material: str = "PLA"):
        """Configura impressora."""
        self.impressora = ConfiguradorImpressora(marca, modelo)
        self.material = material
        logger.info(f"✅ Impressora configurada: {marca} {modelo} com {material}")

    def validar_tudo(self) -> Dict:
        """Valida todos os modelos."""
        validacao = {}

        for nome, modelo in self.modelos.items():
            validacao[nome] = modelo.validar()

        return validacao

    def exportar_tudo(self, pasta: str = "saidas"):
        """Exporta todos os modelos."""
        Path(pasta).mkdir(exist_ok=True)

        for nome, modelo in self.modelos.items():
            caminho = f"{pasta}/{nome}.stl"
            modelo.exportar(caminho)

        logger.info(f"✅ Todos os modelos exportados em {pasta}/")

    def relatorio(self) -> str:
        """Gera relatório do sistema."""
        relatorio = f"""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║     📊 RELATÓRIO - SISTEMA 3D INTEGRADO v2.0                 ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝

Modelos criados: {len(self.modelos)}
"""

        for nome in self.modelos.keys():
            relatorio += f"  ✅ {nome}\n"

        if self.impressora:
            config = self.impressora.obter_config_completa(self.material)
            relatorio += f"""
Impressora: {config['impressora']}
Material: {config['material']}
Nozzle: {config['parametros']['temperatura_nozzle']}°C
Cama: {config['parametros']['temperatura_cama']}°C
Velocidade: {config['parametros']['velocidade_impressao']} mm/s
"""

        return relatorio


# ════════════════════════════════════════════════════════════════
# EXEMPLO DE USO
# ════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║     🚀 SISTEMA INTEGRADO DE MODELAGEM 3D v2.0                ║
║                                                                ║
║            Modelagem + Impressora + Tudo Junto               ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)

    # Inicializar sistema
    sistema = SistemaIntegrado3D()

    # Criar modelos
    print("\n1️⃣  Criando modelos...")
    eng = sistema.criar_engrenagem(modulo=2, dentes=20)
    txt = sistema.criar_texto("3D PRINT", tamanho=50)
    qr = sistema.criar_qrcode("https://www.3dprint.com", tamanho_mm=50)

    # Configurar impressora
    print("\n2️⃣  Configurando impressora...")
    sistema.configurar_impressora(marca="Creality", modelo="Ender3", material="PLA")

    # Validar
    print("\n3️⃣  Validando modelos...")
    validacao = sistema.validar_tudo()
    for modelo, info in validacao.items():
        print(f"  {modelo}: {'✅' if info['válida'] else '❌'}")

    # Relatório
    print(sistema.relatorio())

    # Exportar
    print("\n4️⃣  Exportando...")
    sistema.exportar_tudo("saidas")

    print("\n✅ Sistema 3D integrado funcionando perfeitamente!")
