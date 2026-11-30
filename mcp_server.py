"""
Servidor MCP (Model Context Protocol) para integração com assistentes IA.

Expõe as funcionalidades de impressão 3D como ferramentas disponíveis
para qualquer cliente MCP compatível (Claude, outros LLMs).

Uso:
    python mcp_server.py
"""

import json
import sys
from pathlib import Path
from typing import Any

# Adiciona diretório ao path
sys.path.insert(0, str(Path(__file__).parent))

from geometria.engrenagens import Engrenagem, validar_engrenamento, calcular_distancia_centros
from geometria.texto import Texto3D, criar_etiqueta_simples
from geometria.relevo import RelevodeFoto, gerar_relevo_rapido
from malha.manipulacao import ManipuladorMalha
from malha.exportar import ExportadorMalha


class FerramentasImpressao3D:
    """Wrapper de ferramentas para MCP."""

    @staticmethod
    def gerar_engrenagem(modulo: float, num_dentes: int, angulo_pressao: float = 20,
                         profundidade: float = 5, face_width: float = 10,
                         arquivo_saida: str = "engrenagem.stl") -> dict:
        """
        Gera uma engrenagem com perfil de evolvente.

        Args:
            modulo: Tamanho do dente (mm)
            num_dentes: Número de dentes
            angulo_pressao: Ângulo de pressão (graus, default 20°)
            profundidade: Altura total do dente (mm)
            face_width: Largura axial (mm)
            arquivo_saida: Caminho do arquivo STL

        Returns:
            Dicionário com resultado e parâmetros
        """
        try:
            eng = Engrenagem(modulo, num_dentes, angulo_pressao, profundidade, face_width)
            modelo = eng.gerar_modelo_3d()

            if modelo:
                modelo.export(arquivo_saida)
                params = eng.exportar_parametros()
                return {
                    "sucesso": True,
                    "arquivo": arquivo_saida,
                    "parametros": params,
                    "mensagem": f"Engrenagem gerada: {num_dentes} dentes, módulo {modulo}"
                }
            else:
                return {"sucesso": False, "erro": "Falha ao gerar modelo"}

        except Exception as e:
            return {"sucesso": False, "erro": str(e)}

    @staticmethod
    def gerar_par_engrenagens(modulo: float, num_dentes1: int, num_dentes2: int,
                               arquivo1: str = "eng1.stl",
                               arquivo2: str = "eng2.stl") -> dict:
        """
        Gera um par de engrenagens que engrenam corretamente.

        Args:
            modulo: Módulo (igual para ambas)
            num_dentes1: Dentes da engrenagem 1
            num_dentes2: Dentes da engrenagem 2
            arquivo1: Saída para engrenagem 1
            arquivo2: Saída para engrenagem 2

        Returns:
            Dicionário com resultado
        """
        try:
            eng1 = Engrenagem(modulo, num_dentes1)
            eng2 = Engrenagem(modulo, num_dentes2)

            é_válido, msg = validar_engrenamento(eng1, eng2)

            if not é_válido:
                return {"sucesso": False, "erro": msg}

            dist_centros = calcular_distancia_centros(eng1, eng2)

            modelo1 = eng1.gerar_modelo_3d()
            modelo2 = eng2.gerar_modelo_3d()

            if modelo1 and modelo2:
                modelo1.export(arquivo1)
                modelo2.export(arquivo2)
                return {
                    "sucesso": True,
                    "arquivo1": arquivo1,
                    "arquivo2": arquivo2,
                    "distancia_centros_mm": dist_centros,
                    "mensagem": f"Par gerado: {num_dentes1}T + {num_dentes2}T, distância {dist_centros:.2f}mm"
                }
            else:
                return {"sucesso": False, "erro": "Falha ao gerar modelos"}

        except Exception as e:
            return {"sucesso": False, "erro": str(e)}

    @staticmethod
    def gerar_texto_3d(texto: str, tamanho: float = 20, altura: float = 5,
                       arquivo_saida: str = "texto.stl") -> dict:
        """
        Gera texto em 3D extruidado.

        Args:
            texto: String a converter
            tamanho: Tamanho da fonte (mm)
            altura: Altura de extrusão (mm)
            arquivo_saida: Caminho do arquivo STL

        Returns:
            Dicionário com resultado
        """
        try:
            obj_texto = Texto3D(texto, tamanho=tamanho, altura=altura)
            modelo = obj_texto.gerar_texto_3d()

            if modelo:
                modelo.export(arquivo_saida)
                return {
                    "sucesso": True,
                    "arquivo": arquivo_saida,
                    "texto": texto,
                    "tamanho_mm": tamanho,
                    "altura_extrude_mm": altura,
                    "mensagem": f"Texto '{texto}' gerado"
                }
            else:
                return {"sucesso": False, "erro": "Falha ao gerar"}

        except Exception as e:
            return {"sucesso": False, "erro": str(e)}

    @staticmethod
    def gerar_etiqueta(texto: str, largura: float = 100, altura: float = 50,
                       profundidade: float = 3,
                       arquivo_saida: str = "etiqueta.stl") -> dict:
        """
        Gera uma etiqueta/placa com texto gravado.

        Args:
            texto: Texto a gravar
            largura: Largura da placa (mm)
            altura: Altura da placa (mm)
            profundidade: Profundidade (mm)
            arquivo_saida: Caminho do arquivo STL

        Returns:
            Dicionário com resultado
        """
        try:
            modelo = criar_etiqueta_simples(texto, largura, altura, profundidade)

            if modelo:
                modelo.export(arquivo_saida)
                return {
                    "sucesso": True,
                    "arquivo": arquivo_saida,
                    "texto": texto,
                    "dimensoes_mm": {"largura": largura, "altura": altura, "profundidade": profundidade},
                    "mensagem": f"Etiqueta '{texto}' gerada"
                }
            else:
                return {"sucesso": False, "erro": "Falha ao gerar"}

        except Exception as e:
            return {"sucesso": False, "erro": str(e)}

    @staticmethod
    def foto_para_relevo(caminho_imagem: str, tipo: str = "lithophane",
                        escala_altura: float = 10, resolucao: int = 150,
                        arquivo_saida: str = "relevo.stl") -> dict:
        """
        Converte foto em relevo 3D.

        Args:
            caminho_imagem: Caminho da imagem (JPG, PNG)
            tipo: "lithophane" ou "heightmap"
            escala_altura: Altura máxima do relevo (mm)
            resolucao: Resolução da malha (50-200)
            arquivo_saida: Caminho do arquivo STL

        Returns:
            Dicionário com resultado
        """
        try:
            if not Path(caminho_imagem).exists():
                return {"sucesso": False, "erro": f"Imagem não encontrada: {caminho_imagem}"}

            relevo = RelevodeFoto(caminho_imagem, escala_altura=escala_altura, resolucao=resolucao)

            if tipo == "lithophane":
                malha = relevo.gerar_lithophane()
            else:
                malha = relevo.gerar_malha_gridz()

            malha_simp = relevo.simplificar_malha(malha, fator_reducao=0.6)
            malha_simp.export(arquivo_saida)

            return {
                "sucesso": True,
                "arquivo": arquivo_saida,
                "tipo": tipo,
                "imagem_original": caminho_imagem,
                "escala_altura_mm": escala_altura,
                "resolucao": resolucao,
                "mensagem": f"Relevo {tipo} gerado da imagem"
            }

        except Exception as e:
            return {"sucesso": False, "erro": str(e)}

    @staticmethod
    def validar_malha(caminho_arquivo: str) -> dict:
        """
        Valida um arquivo STL/OBJ/PLY.

        Args:
            caminho_arquivo: Caminho do arquivo

        Returns:
            Dicionário com informações de validação
        """
        try:
            if not Path(caminho_arquivo).exists():
                return {"sucesso": False, "erro": f"Arquivo não encontrado: {caminho_arquivo}"}

            manipulador = ManipuladorMalha(caminho_arquivo)
            validacao = manipulador.validar_malha()

            return {
                "sucesso": True,
                "arquivo": caminho_arquivo,
                "validacao": validacao,
                "mensagem": "Malha validada com sucesso"
            }

        except Exception as e:
            return {"sucesso": False, "erro": str(e)}

    @staticmethod
    def simplificar_malha(caminho_entrada: str, fator_reducao: float = 0.5,
                         arquivo_saida: str = None) -> dict:
        """
        Simplifica uma malha reduzindo o número de faces.

        Args:
            caminho_entrada: Arquivo original
            fator_reducao: Fração de faces a manter (0-1)
            arquivo_saida: Arquivo de saída (default: _simplificado.stl)

        Returns:
            Dicionário com resultado
        """
        try:
            if arquivo_saida is None:
                base = Path(caminho_entrada).stem
                arquivo_saida = f"{base}_simplificado.stl"

            manipulador = ManipuladorMalha(caminho_entrada)
            info_antes = manipulador.obter_info()

            manipulador.simplificar_malha(fator_reducao)
            info_depois = manipulador.obter_info()

            manipulador.exportar(arquivo_saida)

            reducao_pct = 100 * (1 - info_depois['num_faces'] / info_antes['num_faces'])

            return {
                "sucesso": True,
                "arquivo_entrada": caminho_entrada,
                "arquivo_saida": arquivo_saida,
                "faces_antes": info_antes['num_faces'],
                "faces_depois": info_depois['num_faces'],
                "reducao_percentual": reducao_pct,
                "mensagem": f"Malha simplificada: {reducao_pct:.1f}% menos faces"
            }

        except Exception as e:
            return {"sucesso": False, "erro": str(e)}


def listar_ferramentas() -> list:
    """Retorna lista de ferramentas disponíveis."""
    return [
        {
            "name": "gerar_engrenagem",
            "description": "Gera uma engrenagem com perfil de evolvente",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "modulo": {"type": "number", "description": "Módulo da engrenagem (mm)"},
                    "num_dentes": {"type": "integer", "description": "Número de dentes"},
                    "angulo_pressao": {"type": "number", "description": "Ângulo de pressão (graus, default 20)"},
                    "arquivo_saida": {"type": "string", "description": "Arquivo STL de saída"}
                },
                "required": ["modulo", "num_dentes"]
            }
        },
        {
            "name": "gerar_par_engrenagens",
            "description": "Gera um par de engrenagens que engrenam corretamente",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "modulo": {"type": "number", "description": "Módulo (igual para ambas)"},
                    "num_dentes1": {"type": "integer", "description": "Dentes engrenagem 1"},
                    "num_dentes2": {"type": "integer", "description": "Dentes engrenagem 2"},
                    "arquivo1": {"type": "string", "description": "Saída engrenagem 1"},
                    "arquivo2": {"type": "string", "description": "Saída engrenagem 2"}
                },
                "required": ["modulo", "num_dentes1", "num_dentes2"]
            }
        },
        {
            "name": "gerar_texto_3d",
            "description": "Converte texto em sólido 3D extruidado",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "texto": {"type": "string", "description": "Texto a converter"},
                    "tamanho": {"type": "number", "description": "Tamanho da fonte (mm, default 20)"},
                    "altura": {"type": "number", "description": "Altura de extrusão (mm, default 5)"},
                    "arquivo_saida": {"type": "string", "description": "Arquivo STL de saída"}
                },
                "required": ["texto"]
            }
        },
        {
            "name": "gerar_etiqueta",
            "description": "Cria uma etiqueta/placa com texto gravado",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "texto": {"type": "string", "description": "Texto a gravar"},
                    "largura": {"type": "number", "description": "Largura (mm, default 100)"},
                    "altura": {"type": "number", "description": "Altura (mm, default 50)"},
                    "profundidade": {"type": "number", "description": "Profundidade (mm, default 3)"},
                    "arquivo_saida": {"type": "string", "description": "Arquivo STL de saída"}
                },
                "required": ["texto"]
            }
        },
        {
            "name": "foto_para_relevo",
            "description": "Converte foto em relevo 3D (lithophane ou heightmap)",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "caminho_imagem": {"type": "string", "description": "Caminho da imagem (JPG/PNG)"},
                    "tipo": {"type": "string", "enum": ["lithophane", "heightmap"], "description": "Tipo de relevo"},
                    "escala_altura": {"type": "number", "description": "Altura máxima (mm, default 10)"},
                    "resolucao": {"type": "integer", "description": "Resolução da malha (50-200, default 150)"},
                    "arquivo_saida": {"type": "string", "description": "Arquivo STL de saída"}
                },
                "required": ["caminho_imagem"]
            }
        },
        {
            "name": "validar_malha",
            "description": "Valida a integridade de um arquivo STL/OBJ/PLY",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "caminho_arquivo": {"type": "string", "description": "Caminho do arquivo a validar"}
                },
                "required": ["caminho_arquivo"]
            }
        },
        {
            "name": "simplificar_malha",
            "description": "Reduz o número de faces de uma malha",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "caminho_entrada": {"type": "string", "description": "Arquivo original"},
                    "fator_reducao": {"type": "number", "description": "Fração a manter (0-1, default 0.5)"},
                    "arquivo_saida": {"type": "string", "description": "Arquivo simplificado"}
                },
                "required": ["caminho_entrada"]
            }
        }
    ]


def executar_ferramenta(nome: str, parametros: dict) -> dict:
    """Executa uma ferramenta com os parâmetros fornecidos."""
    ferramentas = FerramentasImpressao3D()

    mapa_funcoes = {
        "gerar_engrenagem": ferramentas.gerar_engrenagem,
        "gerar_par_engrenagens": ferramentas.gerar_par_engrenagens,
        "gerar_texto_3d": ferramentas.gerar_texto_3d,
        "gerar_etiqueta": ferramentas.gerar_etiqueta,
        "foto_para_relevo": ferramentas.foto_para_relevo,
        "validar_malha": ferramentas.validar_malha,
        "simplificar_malha": ferramentas.simplificar_malha,
    }

    if nome not in mapa_funcoes:
        return {"erro": f"Ferramenta desconhecida: {nome}"}

    funcao = mapa_funcoes[nome]
    return funcao(**parametros)


if __name__ == "__main__":
    print("╔════════════════════════════════════════════════════════════╗")
    print("║    Servidor MCP - Sistema de Impressão 3D                 ║")
    print("║                                                            ║")
    print("║  Ferramentas disponíveis para clientes MCP:               ║")
    print("╚════════════════════════════════════════════════════════════╝\n")

    ferramentas = listar_ferramentas()

    for i, ferramenta in enumerate(ferramentas, 1):
        print(f"{i}. {ferramenta['name']}")
        print(f"   {ferramenta['description']}\n")

    print(f"\nTotal: {len(ferramentas)} ferramentas disponíveis")
    print("\nEste servidor expõe as ferramentas via MCP para uso em assistentes IA.")
