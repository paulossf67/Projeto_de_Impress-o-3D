"""
Testes unitários para o módulo de engrenagens.

Execute com: python -m pytest test_engrenagens.py -v
"""

import sys
from pathlib import Path
import pytest

# Adiciona diretório pai ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from geometria.engrenagens import Engrenagem, validar_engrenamento, calcular_distancia_centros


class TestEngrenagem:
    """Testes para a classe Engrenagem."""

    def test_criacao_basica(self):
        """Testa criação de uma engrenagem básica."""
        eng = Engrenagem(modulo=2.0, num_dentes=20)

        assert eng.modulo == 2.0
        assert eng.num_dentes == 20
        assert eng.diametro_primitivo == 40.0  # m * z = 2 * 20

    def test_calculo_diametros(self):
        """Testa cálculo correto de diâmetros."""
        eng = Engrenagem(modulo=3.0, num_dentes=15)

        # Diâmetro primitivo = módulo * número de dentes
        assert eng.diametro_primitivo == 45.0

        # Diâmetro externo = primitivo + 2 * adenda
        # adenda = módulo
        esperado_externo = 45.0 + 2 * 3.0
        assert eng.diametro_externo == esperado_externo

    def test_exportar_parametros(self):
        """Testa exportação de parâmetros."""
        eng = Engrenagem(modulo=2.0, num_dentes=20, angulo_pressao=20)
        params = eng.exportar_parametros()

        assert 'modulo' in params
        assert 'num_dentes' in params
        assert 'diametro_primitivo' in params
        assert 'diametro_externo' in params
        assert 'angulo_pressao_graus' in params
        assert params['modulo'] == 2.0
        assert params['num_dentes'] == 20
        assert params['angulo_pressao_graus'] == 20

    def test_modulos_diferentes(self):
        """Testa engrenagens com módulos diferentes."""
        eng1 = Engrenagem(modulo=1.5, num_dentes=20)
        eng2 = Engrenagem(modulo=3.0, num_dentes=20)

        # Mesmo número de dentes, módulos diferentes → diâmetros diferentes
        assert eng1.diametro_primitivo != eng2.diametro_primitivo
        assert eng1.diametro_primitivo == 30.0  # 1.5 * 20
        assert eng2.diametro_primitivo == 60.0  # 3.0 * 20

    def test_dentes_diferentes(self):
        """Testa engrenagens com números de dentes diferentes."""
        eng1 = Engrenagem(modulo=2.0, num_dentes=10)
        eng2 = Engrenagem(modulo=2.0, num_dentes=20)

        # Mesmo módulo, dentes diferentes → diâmetros diferentes
        assert eng1.diametro_primitivo != eng2.diametro_primitivo
        assert eng1.diametro_primitivo == 20.0  # 2 * 10
        assert eng2.diametro_primitivo == 40.0  # 2 * 20


class TestValidacaoEngrenamento:
    """Testes para validação de engrenamento."""

    def test_modulos_iguais_valido(self):
        """Testa validação com módulos iguais (válido)."""
        eng1 = Engrenagem(modulo=2.0, num_dentes=20)
        eng2 = Engrenagem(modulo=2.0, num_dentes=30)

        é_válido, mensagem = validar_engrenamento(eng1, eng2)
        assert é_válido is True
        assert "distância" in mensagem.lower()

    def test_modulos_diferentes_invalido(self):
        """Testa validação com módulos diferentes (inválido)."""
        eng1 = Engrenagem(modulo=2.0, num_dentes=20)
        eng2 = Engrenagem(modulo=3.0, num_dentes=20)

        é_válido, mensagem = validar_engrenamento(eng1, eng2)
        assert é_válido is False

    def test_calculo_distancia_centros(self):
        """Testa cálculo da distância entre centros."""
        eng1 = Engrenagem(modulo=2.0, num_dentes=20)
        eng2 = Engrenagem(modulo=2.0, num_dentes=30)

        distancia = calcular_distancia_centros(eng1, eng2)

        # Distância = (raio1 + raio2)
        # raio1 = diâmetro1 / 2 = 40 / 2 = 20
        # raio2 = diâmetro2 / 2 = 60 / 2 = 30
        # distância = 20 + 30 = 50
        assert distancia == 50.0

    def test_par_pequeno(self):
        """Testa par de engrenagens pequenas."""
        eng1 = Engrenagem(modulo=1.0, num_dentes=10)
        eng2 = Engrenagem(modulo=1.0, num_dentes=10)

        distancia = calcular_distancia_centros(eng1, eng2)
        # Ambas têm diâmetro = 1 * 10 = 10, raio = 5
        # distância = 5 + 5 = 10
        assert distancia == 10.0

    def test_par_grande(self):
        """Testa par de engrenagens grandes."""
        eng1 = Engrenagem(modulo=5.0, num_dentes=50)
        eng2 = Engrenagem(modulo=5.0, num_dentes=100)

        distancia = calcular_distancia_centros(eng1, eng2)
        # eng1: diâmetro = 250, raio = 125
        # eng2: diâmetro = 500, raio = 250
        # distância = 125 + 250 = 375
        assert distancia == 375.0


class TestEvolvente:
    """Testes para geração da evolvente."""

    def test_gerar_evolvente(self):
        """Testa geração do perfil de evolvente."""
        eng = Engrenagem(modulo=2.0, num_dentes=20)

        import numpy as np
        evolvente = eng.gerar_evolvente(angulo_base=0.5, num_pontos=50)

        # Deve retornar array com forma (num_pontos, 2)
        assert isinstance(evolvente, np.ndarray)
        assert evolvente.shape == (50, 2)
        assert len(evolvente) > 0

    def test_perfil_dente(self):
        """Testa geração do perfil de um dente."""
        eng = Engrenagem(modulo=2.0, num_dentes=20)
        perfil = eng.gerar_perfil_dente()

        # Perfil deve ser uma sequência de pontos
        assert len(perfil) > 0
        assert perfil.shape[1] == 2  # Coordenadas x, y


class TestGeracaoModelo3D:
    """Testes para geração do modelo 3D."""

    def test_gerar_modelo_3d(self):
        """Testa geração de modelo 3D."""
        eng = Engrenagem(modulo=2.0, num_dentes=20)
        modelo = eng.gerar_modelo_3d()

        # Deve retornar um objeto válido (CadQuery ou similar)
        # Por enquanto, verifica se não é None
        assert modelo is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
