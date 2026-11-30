#!/usr/bin/env python3
"""
Testes para Sistema de Modelagem 3D Avançado

Testa:
  • Criação de geometrias
  • Operações booleanas
  • Validação de malhas
  • Exportação de formatos
  • Visualização
"""

import pytest
from pathlib import Path
from geometria_avancada import (
    Caixa, Esfera, Cilindro, Cone, Torus, Piramide,
    OperadorBooleano, ValidadorMalha, BibliotecaModelos,
    GerenciadorProjeto3D
)


class TestGeometriaBasica:
    """Testa geometrias básicas."""

    def test_caixa_criacao(self):
        """Testa criação de caixa."""
        caixa = Caixa(largura=10, altura=10, profundidade=10)
        malha = caixa.gerar_modelo_3d()

        assert malha is not None
        assert len(malha.vertices) > 0
        assert len(malha.faces) > 0
        print(f"✅ Caixa: {len(malha.vertices)} vértices, {len(malha.faces)} faces")

    def test_esfera_criacao(self):
        """Testa criação de esfera."""
        esfera = Esfera(raio=5, subdivisoes=3)
        malha = esfera.gerar_modelo_3d()

        assert malha is not None
        assert malha.is_watertight
        print(f"✅ Esfera: {len(malha.vertices)} vértices")

    def test_cilindro_criacao(self):
        """Testa criação de cilindro."""
        cilindro = Cilindro(raio=5, altura=10)
        malha = cilindro.gerar_modelo_3d()

        assert malha is not None
        assert len(malha.vertices) > 0
        print(f"✅ Cilindro: {len(malha.vertices)} vértices")

    def test_cone_criacao(self):
        """Testa criação de cone."""
        cone = Cone(raio=5, altura=10)
        malha = cone.gerar_modelo_3d()

        assert malha is not None
        assert malha.is_valid
        print(f"✅ Cone: volume = {malha.volume:.2f}")

    def test_torus_criacao(self):
        """Testa criação de torus."""
        torus = Torus(raio_maior=10, raio_menor=3)
        malha = torus.gerar_modelo_3d()

        assert malha is not None
        assert malha.is_watertight
        print(f"✅ Torus: área = {malha.area:.2f}")

    def test_piramide_criacao(self):
        """Testa criação de pirâmide."""
        piramide = Piramide(base=10, altura=15)
        malha = piramide.gerar_modelo_3d()

        assert malha is not None
        assert len(malha.faces) == 8  # 2 (base) + 4 (laterais) + 2 (redundante)
        print(f"✅ Pirâmide: volume = {malha.volume:.2f}")


class TestOperacoesBooleanas:
    """Testa operações booleanas."""

    def test_uniao(self):
        """Testa operação de união."""
        caixa = Caixa(largura=10, altura=10, profundidade=10)
        esfera = Esfera(raio=8)

        malha1 = caixa.gerar_modelo_3d()
        malha2 = esfera.gerar_modelo_3d()

        resultado = OperadorBooleano.uniao(malha1, malha2)

        assert resultado is not None
        assert len(resultado.vertices) > 0
        print(f"✅ União: {len(resultado.vertices)} vértices")

    def test_diferenca(self):
        """Testa operação de diferença."""
        caixa = Caixa(largura=20, altura=20, profundidade=20)
        esfera = Esfera(raio=8)

        malha1 = caixa.gerar_modelo_3d()
        malha2 = esfera.gerar_modelo_3d()

        resultado = OperadorBooleano.diferenca(malha1, malha2)

        assert resultado is not None
        print(f"✅ Diferença: volume = {resultado.volume:.2f}")


class TestValidacao:
    """Testa validação de malhas."""

    def test_validacao_caixa(self):
        """Testa validação de caixa."""
        caixa = Caixa()
        malha = caixa.gerar_modelo_3d()
        validacao = ValidadorMalha.verificar_problemas(malha)

        assert isinstance(validacao, dict)
        print(f"✅ Validação: {sum(validacao.values())} problemas encontrados")

    def test_relatorio_malha(self):
        """Testa geração de relatório."""
        esfera = Esfera()
        malha = esfera.gerar_modelo_3d()
        relatorio = ValidadorMalha.relatorio(malha)

        assert "Vértices:" in relatorio
        assert "Válida:" in relatorio
        print("✅ Relatório gerado com sucesso")

    def test_reparo_malha(self):
        """Testa reparo de malha."""
        cilindro = Cilindro()
        malha = cilindro.gerar_modelo_3d()

        malha_original = len(malha.vertices)
        malha_reparada = ValidadorMalha.reparar(malha)

        assert malha_reparada is not None
        print(f"✅ Reparo: {malha_original} → {len(malha_reparada.vertices)} vértices")


class TestExportacao:
    """Testa exportação em diferentes formatos."""

    def test_export_stl(self, tmp_path):
        """Testa exportação STL."""
        caixa = Caixa()
        caminho = tmp_path / "teste.stl"

        caixa.export(str(caminho), formato="stl")

        assert caminho.exists()
        assert caminho.stat().st_size > 0
        print(f"✅ Export STL: {caminho.stat().st_size} bytes")

    def test_export_obj(self, tmp_path):
        """Testa exportação OBJ."""
        esfera = Esfera()
        caminho = tmp_path / "teste.obj"

        esfera.export(str(caminho), formato="obj")

        assert caminho.exists()
        print(f"✅ Export OBJ: {caminho.stat().st_size} bytes")


class TestGerenciadorProjeto:
    """Testa gerenciador de projetos."""

    def test_criar_projeto(self):
        """Testa criação de projeto."""
        projeto = GerenciadorProjeto3D("Projeto Teste")

        assert projeto is not None
        assert projeto.nome == "Projeto Teste"
        print("✅ Projeto criado com sucesso")

    def test_adicionar_geometrias(self):
        """Testa adição de geometrias."""
        projeto = GerenciadorProjeto3D("Projeto")

        caixa = Caixa()
        esfera = Esfera()

        projeto.adicionar_geometria("caixa", caixa)
        projeto.adicionar_geometria("esfera", esfera)

        assert len(projeto.geometrias) == 2
        print("✅ Geometrias adicionadas com sucesso")

    def test_combinar_projeto(self):
        """Testa combinação de geometrias."""
        projeto = GerenciadorProjeto3D("Projeto")

        projeto.adicionar_geometria("caixa", Caixa(largura=10, altura=10, profundidade=10))
        projeto.adicionar_geometria("esfera", Esfera(raio=6))

        malha_combinada = projeto.combinar_uniao()

        assert malha_combinada is not None
        print(f"✅ Combinação: volume = {malha_combinada.volume:.2f}")


class TestBibliotecaModelos:
    """Testa biblioteca de modelos."""

    def test_suporte_impressora(self):
        """Testa modelo de suporte."""
        suporte = BibliotecaModelos.suporte_impressora()
        malha = suporte.gerar_modelo_3d()

        assert malha is not None
        print("✅ Suporte de impressora criado")

    def test_listar_modelos(self):
        """Testa listagem de modelos."""
        modelos = BibliotecaModelos.listar_modelos()

        assert len(modelos) > 0
        assert "suporte_impressora" in modelos
        print(f"✅ {len(modelos)} modelos disponíveis")


class TestPerformance:
    """Testa performance."""

    def test_performance_esfera_alta_subdivisao(self):
        """Testa performance com esfera de alta subdivisão."""
        esfera = Esfera(raio=10, subdivisoes=5)
        malha = esfera.gerar_modelo_3d()

        assert len(malha.vertices) > 100
        assert malha.is_valid
        print(f"✅ Esfera (alta subdivisão): {len(malha.vertices)} vértices")

    def test_performance_multiplas_operacoes(self):
        """Testa performance com múltiplas operações."""
        caixa = Caixa()
        esfera = Esfera()

        malha_caixa = caixa.gerar_modelo_3d()
        malha_esfera = esfera.gerar_modelo_3d()

        # 3 operações booleanas
        resultado1 = OperadorBooleano.uniao(malha_caixa, malha_esfera)
        resultado2 = OperadorBooleano.diferenca(resultado1, malha_esfera)
        resultado3 = OperadorBooleano.uniao(resultado2, caixa.gerar_modelo_3d())

        assert resultado3 is not None
        print("✅ 3 operações booleanas executadas com sucesso")


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
