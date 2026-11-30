"""
Exemplo Completo - Integração de TODAS as funcionalidades

Demonstra como usar:
1. Gerar modelo 3D
2. Visualizar e analisar
3. Salvar no banco de dados
4. Fatiar em G-code
5. Enviar para impressora OctoPrint
6. Registrar impressão
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from geometria import Engrenagem, Texto3D
from visualizador_3d import Visualizador3D
from banco_dados import BancoDados
from fatiador_integrado import FatiadorIntegrado
from octoprint_client import OctoPrintClient
from gerenciador_presets import GerenciadorPresets


def exemplo_fluxo_completo():
    """Fluxo completo: gerar -> visualizar -> BD -> fatiar -> imprimir."""

    print("\n" + "="*70)
    print("EXEMPLO COMPLETO - FLUXO DE IMPRESSAO 3D")
    print("="*70)

    # Criar diretórios
    Path("saidas").mkdir(exist_ok=True)
    Path("dados").mkdir(exist_ok=True)

    # 1. GERAR MODELO
    print("\n[1/6] GERANDO MODELO...")
    print("-" * 70)

    eng = Engrenagem(modulo=2.0, num_dentes=20)
    modelo = eng.gerar_modelo_3d()
    arquivo_stl = "saidas/engrenagem_exemplo.stl"

    if modelo:
        modelo.export(arquivo_stl)
        print(f"✓ Engrenagem gerada: {arquivo_stl}")
        print(f"  - Modulo: 2.0 mm")
        print(f"  - Dentes: 20")
        print(f"  - Diametro primitivo: {eng.diametro_primitivo:.2f} mm")
    else:
        print("✗ Erro ao gerar modelo!")
        return

    # 2. VISUALIZAR E ANALISAR
    print("\n[2/6] ANALISANDO MODELO...")
    print("-" * 70)

    viz = Visualizador3D(arquivo_stl)

    if viz.carregada:
        info = viz.obter_info()
        print(f"✓ Modelo carregado!")
        print(f"  - Vertices: {info['vertices']}")
        print(f"  - Faces: {info['faces']}")
        print(f"  - Volume: {info['volume_mm3']:.2f} mm³")
        print(f"  - Area: {info['area_mm2']:.2f} mm²")
        print(f"  - E fechada: {info['é_fechada']}")

        analise = viz.analisar_imprimibilidade()
        print(f"\n  Imprimibilidade: {'OK' if analise['viavel'] else 'COM PROBLEMAS'}")

        if analise['problemas']:
            print("  Problemas detectados:")
            for problema in analise['problemas']:
                print(f"    - {problema}")
    else:
        print("✗ Erro ao carregar modelo!")
        return

    # 3. SALVAR NO BANCO DE DADOS
    print("\n[3/6] SALVANDO NO BANCO DE DADOS...")
    print("-" * 70)

    db = BancoDados()

    modelo_id = db.salvar_modelo(
        tipo="engrenagem",
        nome="Engrenagem 20T M2.0",
        caminho_arquivo=arquivo_stl,
        parametros={
            "modulo": 2.0,
            "num_dentes": 20,
            "angulo_pressao": 20
        },
        metadados={
            "aplicacao": "Exemplo",
            "material": "PLA",
            "cor": "Branco"
        },
        descricao="Engrenagem de teste para fluxo completo"
    )

    print(f"✓ Modelo salvo no BD")
    print(f"  - ID: {modelo_id}")
    print(f"  - Tipo: Engrenagem")
    print(f"  - Nome: Engrenagem 20T M2.0")

    # 4. FATIAR EM G-CODE
    print("\n[4/6] FATIANDO MODELO...")
    print("-" * 70)

    fatiador = FatiadorIntegrado()

    if fatiador.fatiadora_disponivel():
        info_fatiadora = fatiador.obter_fatiadora_info()
        print(f"✓ Fatiadora detectada: {info_fatiadora['nome']}")

        arquivo_gcode = "saidas/engrenagem_exemplo.gcode"

        resultado = fatiador.fatiar_automatico(arquivo_stl, arquivo_gcode)

        if resultado['sucesso']:
            print(f"✓ Fatiamento concluido!")
            print(f"  - Fatiadora: {resultado['fatiadora']}")
            print(f"  - Arquivo G-code: {resultado['arquivo_saida']}")
            print(f"  - Tamanho: {resultado['tamanho_gcode_mb']:.2f} MB")

            tempo_est = fatiador.obter_tempo_estimado(arquivo_gcode)
            if tempo_est:
                print(f"  - Tempo estimado: {tempo_est:.1f} horas")

            peso_est = fatiador.obter_peso_estimado(arquivo_gcode)
            if peso_est:
                print(f"  - Peso estimado: {peso_est:.1f} gramas")
        else:
            print(f"✗ Erro ao fatiar: {resultado.get('erro', 'Desconhecido')}")
    else:
        print("! Nenhuma fatiadora detectada (pulando fatiamento)")
        print("  Instale: PrusaSlicer, OrcaSlicer ou Cura")

    # 5. ENVIAR PARA IMPRESSORA (Exemplo)
    print("\n[5/6] ENVIANDO PARA IMPRESSORA...")
    print("-" * 70)

    # Exemplo com dados dummy (substitua com seus valores reais)
    print("! Exemplo de como usar OctoPrint (com dados dummy):")
    print("""
    octoprint = OctoPrintClient(
        url="http://seu-raspberry:5000",
        api_key="sua-api-key"
    )

    if octoprint.conectado():
        # Enviar arquivo
        octoprint.enviar_arquivo("engrenagem.gcode", selecionar=True, imprimir=False)

        # Iniciar impressao
        octoprint.iniciar_impressao()

        # Monitorar progresso
        progresso = octoprint.obter_progresso()
        print(f"Progresso: {progresso['progress']['completion']}%")
    """)

    # 6. REGISTRAR IMPRESSAO
    print("\n[6/6] REGISTRANDO IMPRESSAO...")
    print("-" * 70)

    impressao_id = db.registrar_impressao(
        modelo_id=modelo_id,
        status="iniciada",
        material="PLA",
        impressora="Prusa i3 MK3S+",
        notas="Teste do fluxo completo"
    )

    print(f"✓ Impressao registrada")
    print(f"  - ID: {impressao_id}")
    print(f"  - Modelo ID: {modelo_id}")
    print(f"  - Status: Iniciada")
    print(f"  - Impressora: Prusa i3 MK3S+")

    # USAR PRESETS
    print("\n" + "="*70)
    print("USANDO PRESETS...")
    print("="*70)

    presets = GerenciadorPresets(db)

    print("\nPresets disponiveis para Engrenagem:")
    presets_eng = presets.listar_presets_tipo("engrenagem")
    for nome, dados in presets_eng.items():
        print(f"  - {nome}: {dados['descricao']}")

    print("\nAplicando preset 'engrenagem_media':")
    parametros = presets.aplicar_preset("engrenagem_media")
    if parametros:
        print(f"  Parametros: {parametros}")

    # ESTATISTICAS
    print("\n" + "="*70)
    print("ESTATISTICAS DO BANCO DE DADOS...")
    print("="*70)

    stats = db.obter_estatisticas()
    print(f"\nTotal de modelos: {stats['total_modelos']}")
    print(f"Total de impressoes: {stats['total_impressoes']}")
    print(f"Impressoes concluidas: {stats['impressoes_concluidas']}")
    print(f"Tamanho total de arquivos: {stats['tamanho_total_mb']:.2f} MB")
    print(f"Tipos de modelos: {stats['tipos_modelos']}")
    print(f"Tempo total de impressao: {stats['tempo_impressao_total_horas']:.1f} horas")

    # FECHAR BD
    db.fechar()

    print("\n" + "="*70)
    print("FLUXO COMPLETO FINALIZADO!")
    print("="*70 + "\n")


def exemplo_presets():
    """Exemplo usando presets predefinidos."""

    print("\n" + "="*70)
    print("EXEMPLO DE PRESETS")
    print("="*70)

    db = BancoDados()
    presets = GerenciadorPresets(db)

    print("\nPresets disponiveis:")

    for tipo in ["engrenagem", "texto", "etiqueta", "relevo"]:
        lista = presets.listar_presets_tipo(tipo)
        print(f"\n{tipo.upper()}:")
        for nome, dados in lista.items():
            print(f"  - {nome}: {dados['descricao']}")

    print("\nCriando preset customizado...")

    presets.criar_preset(
        nome="engrenagem_mini",
        tipo="engrenagem",
        parametros={
            "modulo": 0.5,
            "num_dentes": 10,
            "angulo_pressao": 20,
            "profundidade": 1.5,
            "face_width": 4
        },
        descricao="Engrenagem miniatura para pequenos projetos"
    )

    print("✓ Preset customizado criado!")

    db.fechar()


def exemplo_historico():
    """Exemplo consultando histórico."""

    print("\n" + "="*70)
    print("EXEMPLO DE HISTORICO")
    print("="*70)

    db = BancoDados()

    print("\nUltimos 5 modelos gerados:")
    modelos = db.listar_modelos(limite=5)

    if modelos:
        for modelo in modelos:
            print(f"  - {modelo['nome']} ({modelo['tipo']})")
            print(f"    Criado em: {modelo['data_criacao']}")
            print(f"    Tamanho: {modelo['tamanho_mb']:.2f} MB")
    else:
        print("  (Nenhum modelo no historico)")

    print("\nUltimas 5 impressoes:")
    impressoes = db.obter_historico_impressoes(limite=5)

    if impressoes:
        for imp in impressoes:
            print(f"  - Modelo ID: {imp['modelo_id']}")
            print(f"    Status: {imp['status']}")
            print(f"    Iniciada em: {imp['data_inicio']}")
    else:
        print("  (Nenhuma impressao no historico)")

    db.fechar()


if __name__ == "__main__":
    try:
        exemplo_fluxo_completo()
        exemplo_presets()
        exemplo_historico()
    except Exception as e:
        print(f"\n[ERRO] {e}")
        import traceback
        traceback.print_exc()
