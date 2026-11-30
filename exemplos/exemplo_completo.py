"""
Exemplo completo: gera uma engrenagem, etiqueta e malha simplificada.

Mostra como usar os mÃ³dulos do projeto programaticamente.
"""

import sys
from pathlib import Path

# Adiciona diretÃ³rio pai ao path
sys.path.insert(0, str(Path(__file__).parent.parent))

from geometria import Engrenagem, Texto3D, criar_etiqueta_simples
from malha import ManipuladorMalha, ExportadorMalha
import trimesh


def exemplo_1_engrenagem():
    """Exemplo 1: Gera uma engrenagem simples."""
    print("\n" + "="*50)
    print("EXEMPLO 1: Gerando Engrenagem")
    print("="*50)

    # Cria engrenagem
    eng = Engrenagem(modulo=2.0, num_dentes=20)

    # Exibe parÃ¢metros
    print("ParÃ¢metros:")
    for chave, valor in eng.exportar_parametros().items():
        print(f"  {chave}: {valor}")

    # Gera modelo 3D
    modelo = eng.gerar_modelo_3d()

    if modelo:
        # Exporta
        saida = Path(__file__).parent.parent / "saidas" / "engrenagem_exemplo.stl"
        saida.parent.mkdir(exist_ok=True)
        modelo.save(str(saida))
        print(f"\n[OK][OK][OK] Engrenagem salva: {saida}")
    else:
        print("\n[OK][OK]— Erro ao gerar modelo")


def exemplo_2_par_engrenagens():
    """Exemplo 2: Gera um par de engrenagens que engrenam."""
    print("\n" + "="*50)
    print("EXEMPLO 2: Gerando Par de Engrenagens")
    print("="*50)

    # Cria duas engrenagens com mesmo mÃ³dulo
    eng1 = Engrenagem(modulo=2.0, num_dentes=20)
    eng2 = Engrenagem(modulo=2.0, num_dentes=30)

    # Valida engrenamento
    Ã©_vÃ¡lido, mensagem = eng1.validar_engrenamento(eng2) if hasattr(eng1, 'validar_engrenamento') else (True, "OK")

    print(f"Engrenagem 1: {eng1.num_dentes} dentes")
    print(f"Engrenagem 2: {eng2.num_dentes} dentes")
    print(f"ValidaÃ§Ã£o: {mensagem}")

    from geometria.engrenagens import calcular_distancia_centros
    dist = calcular_distancia_centros(eng1, eng2)
    print(f"DistÃ¢ncia entre centros: {dist:.2f} mm")


def exemplo_3_etiqueta():
    """Exemplo 3: Gera uma etiqueta com texto."""
    print("\n" + "="*50)
    print("EXEMPLO 3: Gerando Etiqueta com Texto")
    print("="*50)

    # Cria etiqueta
    modelo = criar_etiqueta_simples(
        texto="ETIQUETA 3D",
        largura=100,
        altura=50,
        profundidade=3
    )

    if modelo:
        saida = Path(__file__).parent.parent / "saidas" / "etiqueta_exemplo.stl"
        saida.parent.mkdir(exist_ok=True)
        modelo.save(str(saida))
        print(f"[OK][OK][OK] Etiqueta salva: {saida}")
    else:
        print("[OK][OK]— Erro ao gerar etiqueta")


def exemplo_4_manipulacao_malha():
    """Exemplo 4: Manipula e simplifica uma malha."""
    print("\n" + "="*50)
    print("EXEMPLO 4: Manipulando Malha")
    print("="*50)

    # Cria uma malha simples (cubo)
    malha_simples = trimesh.creation.box(extents=[50, 50, 50])

    # Cria manipulador
    manipulador = ManipuladorMalha(malha_simples)

    # ObtÃ©m informaÃ§Ãµes
    info = manipulador.obter_info()
    print("Malha original:")
    for chave, valor in info.items():
        print(f"  {chave}: {valor}")

    # Aplica transformaÃ§Ãµes
    manipulador.rotacionar('z', 45)
    manipulador.centralizar()

    # Exporta
    saida = Path(__file__).parent.parent / "saidas" / "malha_transformada.stl"
    saida.parent.mkdir(exist_ok=True)
    manipulador.exportar(str(saida))
    print(f"\n[OK][OK][OK] Malha transformada salva: {saida}")


def exemplo_5_simplificacao():
    """Exemplo 5: Simplifica uma malha."""
    print("\n" + "="*50)
    print("EXEMPLO 5: Simplificando Malha")
    print("="*50)

    # Cria uma malha com muitos triÃ¢ngulos
    malha = trimesh.creation.icosphere(subdivisions=5)
    print(f"Malha original: {len(malha.faces)} faces")

    # Simplifica
    manipulador = ManipuladorMalha(malha)
    manipulador.simplificar_malha(fator_reducao=0.2)

    info_depois = manipulador.obter_info()
    print(f"Malha simplificada: {info_depois['num_faces']} faces")

    reducao = 100 * (1 - info_depois['num_faces'] / len(malha.faces))
    print(f"ReduÃ§Ã£o: {reducao:.1f}%")

    # Exporta
    saida = Path(__file__).parent.parent / "saidas" / "icosphere_simplificado.stl"
    saida.parent.mkdir(exist_ok=True)
    manipulador.exportar(str(saida))
    print(f"[OK][OK][OK] Salvo em: {saida}")


def exemplo_6_fluxo_completo():
    """Exemplo 6: Fluxo completo desde criaÃ§Ã£o atÃ© exportaÃ§Ã£o."""
    print("\n" + "="*50)
    print("EXEMPLO 6: Fluxo Completo")
    print("="*50)

    print("\n1. Criando engrenagem...")
    eng = Engrenagem(modulo=1.5, num_dentes=25, profundidade=10)
    modelo1 = eng.gerar_modelo_3d()

    print("2. Criando etiqueta...")
    modelo2 = criar_etiqueta_simples("ENGR. #1", 60, 40, 2)

    print("3. Combinando modelos...")
    if modelo1 and modelo2:
        # Exibe informaÃ§Ãµes
        print(f"\n  Modelo 1: {len(modelo1.vertices)} vÃ©rtices")
        print(f"  Modelo 2: {len(modelo2.vertices)} vÃ©rtices")

        # Exporta
        saida_dir = Path(__file__).parent.parent / "saidas"
        saida_dir.mkdir(exist_ok=True)

        ExportadorMalha.exportar_stl(modelo1, saida_dir / "fluxo_engrenagem.stl")
        ExportadorMalha.exportar_stl(modelo2, saida_dir / "fluxo_etiqueta.stl")

        print(f"\n[OK][OK][OK] Arquivos salvos em: {saida_dir}")


if __name__ == "__main__":
    print("\n")
    print("[OK]•”[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•—")
    print("[OK]•‘      Exemplos de Uso - Sistema de ImpressÃ£o 3D            [OK]•‘")
    print("[OK]•[OK][OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]•[OK]")

    try:
        exemplo_1_engrenagem()
        exemplo_2_par_engrenagens()
        exemplo_3_etiqueta()
        exemplo_4_manipulacao_malha()
        exemplo_5_simplificacao()
        exemplo_6_fluxo_completo()

        print("\n" + "="*50)
        print("[OK][OK][OK] Todos os exemplos executados com sucesso!")
        print("="*50 + "\n")

    except Exception as e:
        print(f"\n[OK][OK]— Erro durante execuÃ§Ã£o: {e}")
        import traceback
        traceback.print_exc()
