"""
Exemplo de uso do servidor MCP com chamadas de ferramentas.

Demonstra como usar as ferramentas de impressÃ£o 3D programaticamente.
"""

import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).parent))

from mcp_server import executar_ferramenta, listar_ferramentas


def exemplo_1_engrenagem_simples():
    """Exemplo 1: Gera uma engrenagem simples."""
    print("\n" + "="*60)
    print("EXEMPLO 1: Engrenagem Simples")
    print("="*60)

    resultado = executar_ferramenta(
        "gerar_engrenagem",
        {
            "modulo": 2.0,
            "num_dentes": 20,
            "arquivo_saida": "saidas/mcp_engrenagem_simples.stl"
        }
    )

    print(json.dumps(resultado, indent=2, ensure_ascii=False))


def exemplo_2_par_engrenagens():
    """Exemplo 2: Gera um par de engrenagens que engrenam."""
    print("\n" + "="*60)
    print("EXEMPLO 2: Par de Engrenagens")
    print("="*60)

    resultado = executar_ferramenta(
        "gerar_par_engrenagens",
        {
            "modulo": 2.5,
            "num_dentes1": 15,
            "num_dentes2": 25,
            "arquivo1": "saidas/mcp_eng1.stl",
            "arquivo2": "saidas/mcp_eng2.stl"
        }
    )

    print(json.dumps(resultado, indent=2, ensure_ascii=False))


def exemplo_3_texto():
    """Exemplo 3: Gera texto 3D."""
    print("\n" + "="*60)
    print("EXEMPLO 3: Texto 3D")
    print("="*60)

    resultado = executar_ferramenta(
        "gerar_texto_3d",
        {
            "texto": "IMPRESSAO 3D",
            "tamanho": 25,
            "altura": 8,
            "arquivo_saida": "saidas/mcp_texto.stl"
        }
    )

    print(json.dumps(resultado, indent=2, ensure_ascii=False))


def exemplo_4_etiqueta():
    """Exemplo 4: Gera uma etiqueta."""
    print("\n" + "="*60)
    print("EXEMPLO 4: Etiqueta com Texto Gravado")
    print("="*60)

    resultado = executar_ferramenta(
        "gerar_etiqueta",
        {
            "texto": "ETIQUETA MCP",
            "largura": 120,
            "altura": 60,
            "profundidade": 4,
            "arquivo_saida": "saidas/mcp_etiqueta.stl"
        }
    )

    print(json.dumps(resultado, indent=2, ensure_ascii=False))


def exemplo_5_criar_imagem_teste():
    """Cria uma imagem de teste para lithophane."""
    from PIL import Image, ImageDraw

    print("\nCriando imagem de teste...")

    # Cria imagem simples
    img = Image.new('RGB', (200, 200), 'white')
    draw = ImageDraw.Draw(img)

    # Desenha cÃ­rculos
    draw.ellipse([20, 20, 180, 180], outline='black', width=5)
    draw.ellipse([50, 50, 150, 150], outline='black', width=3)
    draw.ellipse([80, 80, 120, 120], fill='black')

    # Salva
    img_path = "saidas/teste_lithophane.jpg"
    Path(img_path).parent.mkdir(exist_ok=True)
    img.save(img_path)

    print(f"[OK][OK][OK] Imagem criada: {img_path}")
    return img_path


def exemplo_6_foto_para_relevo():
    """Exemplo 6: Converte foto em relevo."""
    print("\n" + "="*60)
    print("EXEMPLO 6: Foto [OK]†’ Lithophane")
    print("="*60)

    # Cria imagem de teste
    img_path = exemplo_5_criar_imagem_teste()

    resultado = executar_ferramenta(
        "foto_para_relevo",
        {
            "caminho_imagem": img_path,
            "tipo": "lithophane",
            "escala_altura": 8,
            "resolucao": 100,
            "arquivo_saida": "saidas/mcp_lithophane.stl"
        }
    )

    print(json.dumps(resultado, indent=2, ensure_ascii=False))


def exemplo_7_fluxo_conversa():
    """Exemplo 7: Fluxo conversacional simulando LLM."""
    print("\n" + "="*60)
    print("EXEMPLO 7: Fluxo Conversacional (Simulado)")
    print("="*60)

    print("""
UsuÃ¡rio: "Preciso de uma engrenagem de 30 dentes que encaixe com uma de 40."

Assistente: Vou criar um par de engrenagens que engrenam corretamente.
            Usando mÃ³dulo padrÃ£o de 2.0mm.
    """)

    resultado = executar_ferramenta(
        "gerar_par_engrenagens",
        {
            "modulo": 2.0,
            "num_dentes1": 30,
            "num_dentes2": 40,
            "arquivo1": "saidas/mcp_pedido_eng1.stl",
            "arquivo2": "saidas/mcp_pedido_eng2.stl"
        }
    )

    if resultado.get("sucesso"):
        print(f"""
Assistente: Pronto! Criei o par de engrenagens:
  [OK][OK]¢ Engrenagem 1: {resultado.get('arquivo1')}
  [OK][OK]¢ Engrenagem 2: {resultado.get('arquivo2')}
  [OK][OK]¢ DistÃ¢ncia entre centros: {resultado.get('distancia_centros_mm'):.2f}mm

Dica: Monte as engrenagens a esta distÃ¢ncia para engrenamento suave.
        """)
    else:
        print(f"Erro: {resultado.get('erro')}")


def exemplo_8_validacao():
    """Exemplo 8: Valida uma malha."""
    print("\n" + "="*60)
    print("EXEMPLO 8: ValidaÃ§Ã£o de Malha")
    print("="*60)

    # Primeiro gera uma malha
    print("1. Gerando malha...")
    gen_resultado = executar_ferramenta(
        "gerar_engrenagem",
        {
            "modulo": 2.0,
            "num_dentes": 20,
            "arquivo_saida": "saidas/mcp_validacao_teste.stl"
        }
    )

    if gen_resultado.get("sucesso"):
        print("   [OK][OK][OK] Malha gerada")

        # Depois valida
        print("2. Validando malha...")
        val_resultado = executar_ferramenta(
            "validar_malha",
            {"caminho_arquivo": "saidas/mcp_validacao_teste.stl"}
        )

        print(json.dumps(val_resultado, indent=2, ensure_ascii=False))


def listar_todas_ferramentas():
    """Lista todas as ferramentas disponÃ­veis."""
    print("\n" + "="*60)
    print("FERRAMENTAS DISPONÃVEIS")
    print("="*60)

    ferramentas = listar_ferramentas()

    for ferramenta in ferramentas:
        print(f"\n[OK][OK][OK][OK] {ferramenta['name']}")
        print(f"   {ferramenta['description']}")
        print(f"   ParÃ¢metros: {list(ferramenta['inputSchema']['properties'].keys())}")


if __name__ == "__main__":
    print("\n")
    print("[OK]•”[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•—")
    print("[OK]•‘      Exemplos de Uso - Servidor MCP                       [OK]•‘")
    print("[OK]•‘   Sistema de ImpressÃ£o 3D via Assistente IA              [OK]•‘")
    print("[OK]•[OK][OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]")

    # Cria diretÃ³rio de saÃ­da
    Path("saidas").mkdir(exist_ok=True)

    try:
        listar_todas_ferramentas()
        exemplo_1_engrenagem_simples()
        exemplo_2_par_engrenagens()
        exemplo_3_texto()
        exemplo_4_etiqueta()
        exemplo_6_foto_para_relevo()
        exemplo_7_fluxo_conversa()
        exemplo_8_validacao()

        print("\n" + "="*60)
        print("[OK][OK][OK] Todos os exemplos executados com sucesso!")
        print(f"  Arquivos gerados em: saidas/")
        print("="*60 + "\n")

    except Exception as e:
        print(f"\n[OK][OK]— Erro: {e}")
        import traceback
        traceback.print_exc()
