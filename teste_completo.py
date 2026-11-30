"""
Script de teste completo do sistema.

Executa testes de todas as funcionalidades principais
e gera um relatrio de sucesso/erro.
"""

import sys
from pathlib import Path
import json
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

from geometria import Engrenagem, Texto3D, RelevodeFoto
from malha import ManipuladorMalha, ExportadorMalha
from mcp_server import executar_ferramenta
import trimesh


class TestadorSistema:
    """Executor de testes do sistema."""

    def __init__(self):
        self.testes_passou = 0
        self.testes_falhou = 0
        self.resultados = []
        Path("saidas").mkdir(exist_ok=True)

    def teste(self, nome, funcao):
        """Executa um teste e registra resultado."""
        print(f"\n Testando: {nome}")
        try:
            funcao()
            self.testes_passou += 1
            self.resultados.append({"teste": nome, "status": " PASSOU"})
            print(f"    PASSOU")
        except Exception as e:
            self.testes_falhou += 1
            self.resultados.append({"teste": nome, "status": f" FALHOU: {str(e)}"})
            print(f"    FALHOU: {e}")

    def teste_engrenagem_basica(self):
        """Teste 1: Criao de engrenagem bsica."""
        eng = Engrenagem(modulo=2.0, num_dentes=20)

        assert eng.modulo == 2.0
        assert eng.num_dentes == 20
        assert eng.diametro_primitivo == 40.0

        parametros = eng.exportar_parametros()
        assert 'diametro_externo' in parametros
        assert parametros['angulo_pressao_graus'] == 20

    def teste_par_engrenagens(self):
        """Teste 2: Validao de par engrenado."""
        from geometria.engrenagens import validar_engrenamento, calcular_distancia_centros

        eng1 = Engrenagem(modulo=2.0, num_dentes=20)
        eng2 = Engrenagem(modulo=2.0, num_dentes=30)

        _vlido, msg = validar_engrenamento(eng1, eng2)
        assert _vlido is True

        dist = calcular_distancia_centros(eng1, eng2)
        assert dist == 50.0  # (20+30)*2/2

    def teste_texto_3d(self):
        """Teste 3: Criao de texto 3D."""
        obj_texto = Texto3D("TESTE", tamanho=20, altura=5)
        modelo = obj_texto.gerar_texto_3d()

        assert modelo is not None
        # Salva para verificar
        modelo.save("saidas/teste_texto.stl")

    def teste_etiqueta(self):
        """Teste 4: Criao de etiqueta."""
        from geometria import criar_etiqueta_simples

        modelo = criar_etiqueta_simples("ETIQ", 80, 40, 3)
        assert modelo is not None
        modelo.save("saidas/teste_etiqueta.stl")

    def teste_malha_trimesh(self):
        """Teste 5: Operaes com trimesh."""
        # Cria malha simples (cubo)
        malha = trimesh.creation.box(extents=[50, 50, 50])

        assert len(malha.vertices) > 0
        assert len(malha.faces) > 0
        assert malha.is_valid

        malha.export("saidas/teste_cubo.stl")

    def teste_manipulador_malha(self):
        """Teste 6: Manipulador de malha."""
        malha = trimesh.creation.box(extents=[30, 40, 50])
        manipulador = ManipuladorMalha(malha)

        # Testa validao
        validacao = manipulador.validar_malha()
        assert validacao['_vlida'] is True

        # Testa transformaes
        manipulador.rotacionar('z', 45)
        manipulador.centralizar()
        manipulador.escalar(1.5)

        # Testa exportao
        manipulador.exportar("saidas/teste_transformado.stl")

    def teste_simplificacao(self):
        """Teste 7: Simplificao de malha."""
        # Cria malha complexa
        malha = trimesh.creation.icosphere(subdivisions=4)
        faces_original = len(malha.faces)

        manipulador = ManipuladorMalha(malha)
        manipulador.simplificar_malha(fator_reducao=0.3)

        faces_simplificada = len(manipulador.malha.faces)
        assert faces_simplificada < faces_original

        manipulador.exportar("saidas/teste_simplificado.stl")

    def teste_mcp_engrenagem(self):
        """Teste 8: MCP - Gerar engrenagem."""
        resultado = executar_ferramenta(
            "gerar_engrenagem",
            {
                "modulo": 2.0,
                "num_dentes": 15,
                "arquivo_saida": "saidas/teste_mcp_eng.stl"
            }
        )

        assert resultado['sucesso'] is True
        assert Path(resultado['arquivo']).exists()

    def teste_mcp_par(self):
        """Teste 9: MCP - Gerar par de engrenagens."""
        resultado = executar_ferramenta(
            "gerar_par_engrenagens",
            {
                "modulo": 2.0,
                "num_dentes1": 20,
                "num_dentes2": 25,
                "arquivo1": "saidas/teste_mcp_eng1.stl",
                "arquivo2": "saidas/teste_mcp_eng2.stl"
            }
        )

        assert resultado['sucesso'] is True
        assert 'distancia_centros_mm' in resultado

    def teste_mcp_texto(self):
        """Teste 10: MCP - Gerar texto."""
        resultado = executar_ferramenta(
            "gerar_texto_3d",
            {
                "texto": "MCP_TEST",
                "arquivo_saida": "saidas/teste_mcp_texto.stl"
            }
        )

        assert resultado['sucesso'] is True

    def teste_mcp_etiqueta(self):
        """Teste 11: MCP - Gerar etiqueta."""
        resultado = executar_ferramenta(
            "gerar_etiqueta",
            {
                "texto": "MCP_ETIQ",
                "arquivo_saida": "saidas/teste_mcp_etiqueta.stl"
            }
        )

        assert resultado['sucesso'] is True

    def teste_criar_imagem(self):
        """Teste 12: Criar imagem de teste."""
        from PIL import Image, ImageDraw

        img = Image.new('RGB', (100, 100), 'white')
        draw = ImageDraw.Draw(img)
        draw.rectangle([20, 20, 80, 80], outline='black', width=3)
        draw.ellipse([30, 30, 70, 70], fill='black')

        img.save("saidas/teste_imagem.jpg")
        assert Path("saidas/teste_imagem.jpg").exists()

    def teste_mcp_relevo(self):
        """Teste 13: MCP - Foto para relevo."""
        resultado = executar_ferramenta(
            "foto_para_relevo",
            {
                "caminho_imagem": "saidas/teste_imagem.jpg",
                "tipo": "lithophane",
                "resolucao": 50,
                "arquivo_saida": "saidas/teste_mcp_litho.stl"
            }
        )

        assert resultado['sucesso'] is True

    def teste_mcp_validacao(self):
        """Teste 14: MCP - Validar malha."""
        resultado = executar_ferramenta(
            "validar_malha",
            {"caminho_arquivo": "saidas/teste_mcp_eng.stl"}
        )

        assert resultado['sucesso'] is True
        assert 'validacao' in resultado

    def teste_mcp_simplificacao(self):
        """Teste 15: MCP - Simplificar malha."""
        resultado = executar_ferramenta(
            "simplificar_malha",
            {
                "caminho_entrada": "saidas/teste_mcp_litho.stl",
                "fator_reducao": 0.5,
                "arquivo_saida": "saidas/teste_mcp_litho_simp.stl"
            }
        )

        assert resultado['sucesso'] is True

    def executar_testes(self):
        """Executa todos os testes."""
        print("\n" + "="*60)
        print("TESTE COMPLETO DO SISTEMA DE IMPRESSO 3D")
        print("="*60)

        self.teste("Engrenagem Bsica", self.teste_engrenagem_basica)
        self.teste("Par de Engrenagens", self.teste_par_engrenagens)
        self.teste("Texto 3D", self.teste_texto_3d)
        self.teste("Etiqueta", self.teste_etiqueta)
        self.teste("Malha Trimesh", self.teste_malha_trimesh)
        self.teste("Manipulador de Malha", self.teste_manipulador_malha)
        self.teste("Simplificao", self.teste_simplificacao)
        self.teste("MCP - Engrenagem", self.teste_mcp_engrenagem)
        self.teste("MCP - Par Engrenagem", self.teste_mcp_par)
        self.teste("MCP - Texto", self.teste_mcp_texto)
        self.teste("MCP - Etiqueta", self.teste_mcp_etiqueta)
        self.teste("Criar Imagem de Teste", self.teste_criar_imagem)
        self.teste("MCP - Foto para Relevo", self.teste_mcp_relevo)
        self.teste("MCP - Validao", self.teste_mcp_validacao)
        self.teste("MCP - Simplificao", self.teste_mcp_simplificacao)

    def gerar_relatorio(self):
        """Gera relatrio de testes."""
        total = self.testes_passou + self.testes_falhou
        percentual = (self.testes_passou / total * 100) if total > 0 else 0

        print("\n" + "="*60)
        print("RELATRIO DE TESTES")
        print("="*60)
        print(f"\n Passou:  {self.testes_passou}")
        print(f" Falhou:  {self.testes_falhou}")
        print(f" Total:   {total}")
        print(f" Taxa:    {percentual:.1f}%")

        # Salva relatrio em JSON
        relatorio = {
            "timestamp": datetime.now().isoformat(),
            "total_testes": total,
            "passou": self.testes_passou,
            "falhou": self.testes_falhou,
            "percentual_sucesso": percentual,
            "detalhes": self.resultados
        }

        with open("saidas/relatorio_testes.json", 'w') as f:
            json.dump(relatorio, f, indent=2, ensure_ascii=False)

        print(f"\n Relatrio salvo em: saidas/relatorio_testes.json")

        # Resumo visual
        if self.testes_falhou == 0:
            print("\n TODOS OS TESTES PASSARAM!")
        else:
            print(f"\n  {self.testes_falhou} teste(s) falharam. Verifique os detalhes acima.")

        print("\n" + "="*60)

        return self.testes_falhou == 0


if __name__ == "__main__":
    testador = TestadorSistema()

    try:
        testador.executar_testes()
        sucesso = testador.gerar_relatorio()
        sys.exit(0 if sucesso else 1)

    except KeyboardInterrupt:
        print("\n\n  Testes interrompidos pelo usurio")
        sys.exit(1)
    except Exception as e:
        print(f"\n\n Erro crtico: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
