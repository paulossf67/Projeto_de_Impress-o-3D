"""
Exemplo - Machine Learning para Otimização

Demonstra predição, detecção de falhas e recomendações.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from banco_dados import BancoDados
from machine_learning import (
    PreditorTempoImpressao,
    DetectorFalhas,
    RecomendadorParametros,
    EstimadorPeso,
    AnalisadorSistema
)


def exemplo_ml_completo():
    """Demonstra uso de todos os módulos ML."""

    print("\n" + "="*70)
    print("EXEMPLO - MACHINE LEARNING PARA OTIMIZAÇÃO")
    print("="*70)

    # Inicializar BD
    db = BancoDados()

    # Adicionar alguns dados de teste
    print("\n[1/5] Preparando dados de teste...")
    print("-" * 70)

    # Simular impressões anteriores
    for i in range(5):
        modelo_id = db.salvar_modelo(
            tipo="engrenagem",
            nome=f"Engrenagem Teste {i}",
            caminho_arquivo=f"saidas/eng_{i}.stl",
            parametros={"modulo": 2.0 + i*0.5, "num_dentes": 15 + i*5}
        )

        db.registrar_impressao(
            modelo_id=modelo_id,
            status="concluida" if i % 3 != 0 else "falhou",
            material="PLA" if i % 2 == 0 else "PETG",
            impressora="Prusa i3 MK3S+" if i % 2 == 0 else "Creality Ender 3",
            notas=f"Impressão teste {i}"
        )

        if i % 3 != 0:
            db.atualizar_impressao(
                i + 1,
                tempo_horas=2.0 + i*0.5,
                peso_gramas=50 + i*10
            )

    print("✓ 5 impressões de teste adicionadas ao BD")

    # 1. PREDITOR DE TEMPO
    print("\n[2/5] PREDITOR DE TEMPO DE IMPRESSÃO")
    print("-" * 70)

    preditor = PreditorTempoImpressao(db)

    if preditor.modelo_treinado:
        print("✓ Modelo treinado com histórico")

        # Prever tempo para nova engrenagem
        predicao = preditor.prever_tempo(
            tamanho_mb=0.05,
            num_dentes=25,
            modulo=2.5
        )

        print(f"\nEngrenagem 25T M2.5:")
        print(f"  Tempo estimado: {predicao['tempo_estimado_horas']:.2f} horas")
        print(f"  Intervalo confiança: {predicao['intervalo_confianca'][0]:.2f}h - {predicao['intervalo_confianca'][1]:.2f}h")
        print(f"  Confiança: {predicao['confianca_predicao']*100:.0f}%")
    else:
        print("! Modelo requer mais dados (5+ impressões)")

    # 2. DETECTOR DE FALHAS
    print("\n[3/5] DETECTOR DE PADRÕES DE FALHA")
    print("-" * 70)

    detector = DetectorFalhas(db)

    risco_pla = detector.detectar_risco("PLA", "Prusa i3 MK3S+")
    risco_petg = detector.detectar_risco("PETG", "Creality Ender 3")

    print("\nAnálise de Risco:")
    print(f"\nPLA + Prusa:")
    print(f"  Risco: {risco_pla['risco_falha']*100:.0f}%")
    print(f"  {risco_pla['recomendacao']}")
    print(f"  Histórico: {risco_pla['historico']}")

    print(f"\nPETG + Creality:")
    print(f"  Risco: {risco_petg['risco_falha']*100:.0f}%")
    print(f"  {risco_petg['recomendacao']}")
    print(f"  Histórico: {risco_petg['historico']}")

    # 3. RECOMENDADOR DE PARÂMETROS
    print("\n[4/5] RECOMENDADOR DE PARÂMETROS OTIMIZADOS")
    print("-" * 70)

    recomendador = RecomendadorParametros(db)

    for tipo in ["engrenagem", "texto", "relevo"]:
        recom = recomendador.recomendar(tipo)

        print(f"\n{tipo.upper()}:")
        print(f"  {recom['recomendacao']}")
        confianca = recom.get('confianca', 0)
        print(f"  Confiança: {confianca*100:.0f}%")
        print(f"  Parâmetros: {recom['parametros']}")

    # 4. ESTIMADOR DE PESO
    print("\n[5/5] ESTIMADOR DE PESO E CUSTO")
    print("-" * 70)

    estimador = EstimadorPeso()

    volume_teste = 12485  # mm³ (da engrenagem do exemplo anterior)

    for material in ["PLA", "PETG", "ABS"]:
        peso = estimador.estimar_peso(volume_teste, material)
        custo = estimador.calcular_custo(peso, preco_kg=25.0)

        print(f"\n{material}:")
        print(f"  Peso estimado: {peso:.2f}g")
        print(f"  Custo (R$25/kg): R$ {custo:.2f}")

    # 5. ANÁLISE COMPLETA DO SISTEMA
    print("\n" + "="*70)
    print("ANÁLISE COMPLETA DO SISTEMA")
    print("="*70)

    analisador = AnalisadorSistema(db)
    analise = analisador.analise_completa()

    if analise:
        print(f"\nData: {analise.get('data')}")
        print(f"\nEstatísticas:")
        stats = analise.get('estatisticas', {})
        print(f"  Total de modelos: {stats.get('total_modelos', 0)}")
        print(f"  Total de impressões: {stats.get('total_impressoes', 0)}")
        print(f"  Impressões concluídas: {stats.get('impressoes_concluidas', 0)}")

        print(f"\nModelo ML:")
        ml = analise.get('modelo_ml', {})
        print(f"  Treinado: {ml.get('tempo_treinado')}")
        print(f"  Amostras: {ml.get('amostras')}")

    # RESUMO
    print("\n" + "="*70)
    print("FUNCIONALIDADES DE ML IMPLEMENTADAS")
    print("="*70)

    print("""
    1. PREDIÇÃO DE TEMPO
       ✓ Treina com histórico de impressões
       ✓ Prediz tempo para novos modelos
       ✓ Fornece intervalo de confiança
       ✓ Ajusta por complexidade

    2. DETECÇÃO DE FALHAS
       ✓ Analisa taxa de falha por material/impressora
       ✓ Recomenda risco (baixo/médio/alto)
       ✓ Baseado em padrões históricos

    3. RECOMENDAÇÃO DE PARÂMETROS
       ✓ Encontra parâmetros ótimos do histórico
       ✓ Calcula mediana de parâmetros bem-sucedidos
       ✓ Recomenda por tipo de modelo

    4. ESTIMAÇÃO DE PESO
       ✓ Calcula peso baseado em volume
       ✓ Suporta múltiplos materiais
       ✓ Estima custo de filamento
       ✓ Adiciona margem para suportes

    5. ANÁLISE DO SISTEMA
       ✓ Integra todos os módulos
       ✓ Fornece visão geral do sistema
       ✓ Identifica tendências

    PRÓXIMA FASE:
    - Integração com API REST
    - Dashboard com visualizações ML
    - Alertas inteligentes
    """)

    db.fechar()

    print("\n" + "="*70)
    print("✓ Exemplo ML Concluído!")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        exemplo_ml_completo()
    except Exception as e:
        print(f"\n[ERRO] {e}")
        import traceback
        traceback.print_exc()
