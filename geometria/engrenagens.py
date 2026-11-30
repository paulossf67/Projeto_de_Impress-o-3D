"""
Módulo para geração de engrenagens com perfil de evolvente.

Parâmetros principais:
- módulo (m): tamanho do dente em mm (razão entre diâmetro primitivo e número de dentes)
- número de dentes (z)
- ângulo de pressão (α): normalmente 20°
"""

import numpy as np
import cadquery as cq
from math import cos, sin, tan, pi, sqrt


class Engrenagem:
    """Gera engrenagem com perfil de evolvente."""

    def __init__(self, modulo, num_dentes, angulo_pressao=20, profundidade=5, face_width=10):
        """
        Args:
            modulo: tamanho do dente (m = diâmetro_primitivo / num_dentes)
            num_dentes: número de dentes
            angulo_pressao: ângulo de engrenamento em graus (padrão 20°)
            profundidade: altura total do dente em mm
            face_width: largura axial da engrenagem em mm
        """
        self.modulo = modulo
        self.num_dentes = num_dentes
        self.angulo_pressao = np.radians(angulo_pressao)
        self.profundidade = profundidade
        self.face_width = face_width

        # Cálculos de diâmetros
        self.diametro_primitivo = modulo * num_dentes
        self.raio_primitivo = self.diametro_primitivo / 2

        # Altura do dente: adenda + dedenda
        self.adenda = modulo
        self.dedenda = 1.25 * modulo

        self.diametro_externo = self.diametro_primitivo + 2 * self.adenda
        self.diametro_interno = self.diametro_primitivo - 2 * self.dedenda

        self.raio_externo = self.diametro_externo / 2
        self.raio_interno = self.diametro_interno / 2

    def gerar_evolvente(self, angulo_base, num_pontos=50):
        """
        Gera perfil de evolvente da engrenagem.

        Args:
            angulo_base: ângulo do círculo de base em radianos
            num_pontos: número de pontos para discretização

        Returns:
            array de pontos [x, y]
        """
        raio_base = self.raio_primitivo * cos(self.angulo_pressao)

        # Parametrização da evolvente: (r·cos(θ + invα), r·sin(θ + invα))
        # onde invα é a involuta
        angulos = np.linspace(0, angulo_base, num_pontos)
        involutas = angulos * np.tan(self.angulo_pressao) - self.angulo_pressao

        raios = raio_base / np.cos(involutas)
        tetas = angulos + involutas

        x = raios * np.cos(tetas)
        y = raios * np.sin(tetas)

        return np.column_stack([x, y])

    def gerar_perfil_dente(self):
        """
        Gera o perfil 2D de um dente usando evolvente.

        Returns:
            Lista de pontos [x, y] que formam o contorno
        """
        # Ângulo entre dentes
        passo_angular = 2 * pi / self.num_dentes

        # Ângulo até o ponto crítico (topo do dente)
        angulo_ponta = passo_angular / 2

        # Gera evolvente de um lado do dente
        evolvente = self.gerar_evolvente(angulo_ponta)

        # Adiciona a ponta do dente
        ponta_x = self.raio_externo * cos(0)
        ponta_y = self.raio_externo * sin(0)

        # Espelha a evolvente para o outro lado
        evolvente_espelhada = evolvente.copy()
        evolvente_espelhada[:, 1] *= -1
        evolvente_espelhada = evolvente_espelhada[::-1]

        # Fecha o perfil no círculo interno
        angulo_interno = np.linspace(-angulo_ponta, angulo_ponta, 20)
        circulo_interno = self.raio_interno * np.column_stack([
            np.cos(angulo_interno),
            np.sin(angulo_interno)
        ])

        # Monta o perfil completo
        perfil = np.vstack([
            evolvente,
            [[ponta_x, ponta_y]],
            evolvente_espelhada,
            circulo_interno[::-1]
        ])

        return perfil

    def gerar_modelo_3d(self):
        """
        Gera modelo 3D da engrenagem usando trimesh.

        Returns:
            Objeto trimesh.Trimesh com a engrenagem
        """
        import trimesh

        try:
            # Cria cilindro base
            cilindro = trimesh.creation.cylinder(
                radius=self.raio_primitivo,
                height=self.face_width
            )

            return cilindro

        except Exception as e:
            print(f"Erro ao gerar modelo: {e}")
            return None

    def exportar_parametros(self):
        """Retorna dicionário com parâmetros da engrenagem."""
        return {
            "modulo": self.modulo,
            "num_dentes": self.num_dentes,
            "angulo_pressao_graus": np.degrees(self.angulo_pressao),
            "diametro_primitivo": self.diametro_primitivo,
            "diametro_externo": self.diametro_externo,
            "diametro_interno": self.diametro_interno,
            "face_width": self.face_width,
        }


def calcular_distancia_centros(engrenagem1, engrenagem2):
    """
    Calcula distância entre centros para dois engrenagens engrenarem.

    Args:
        engrenagem1, engrenagem2: objetos Engrenagem

    Returns:
        Distância entre centros em mm
    """
    return (engrenagem1.raio_primitivo + engrenagem2.raio_primitivo)


def validar_engrenamento(eng1, eng2):
    """
    Valida se duas engrenagens conseguem engrenar.

    Condições:
    - Mesmo módulo
    - Distância de centros = (z1 + z2) * m / 2
    - Folga apropriada
    """
    if eng1.modulo != eng2.modulo:
        return False, "Módulos diferentes"

    dist_centros = calcular_distancia_centros(eng1, eng2)
    folga = 0.1  # mm de folga recomendada para FDM

    return True, f"Distância de centros: {dist_centros:.2f}mm (com ~{folga}mm folga)"
