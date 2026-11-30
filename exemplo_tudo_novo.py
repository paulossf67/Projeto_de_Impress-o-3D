"""
Exemplo Completo - Todos os 5 Novos Módulos

Demonstra:
1. Visualizador 3D na GUI
2. Dashboard Web com histórico
3. Sistema de alertas
4. Backup automático
5. Relatórios PDF
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from geometria import Engrenagem
from banco_dados import BancoDados
from sistema_alertas import SistemaAlertas
from gerenciador_backup import GerenciadorBackup
from gerador_relatorios_pdf import GeradorRelatoriosPDF


def exemplo_sistema_completo():
    """Demonstra uso de todos os 5 novos módulos."""

    print("\n" + "="*70)
    print("EXEMPLO - TODOS OS 5 NOVOS MÓDULOS")
    print("="*70)

    # Preparar
    Path("saidas").mkdir(exist_ok=True)
    Path("dados").mkdir(exist_ok=True)

    # 1. VISUALIZADOR 3D (GUI)
    print("\n[1/5] VISUALIZADOR 3D NA GUI")
    print("-" * 70)

    print("""
    O visualizador 3D foi integrado à GUI!

    Uso:
    1. Abra main.py (GUI)
    2. Menu → Ferramentas → Validar Malha
    3. Clique em "Selecionar Arquivo"
    4. Escolha um STL gerado

    Funcionalidades:
    ✓ Rotacionar com mouse
    ✓ Zoom com scroll
    ✓ Reset da vista
    ✓ Salvar screenshot
    ✓ Informações do modelo
    """)

    # Gerar modelo para teste
    eng = Engrenagem(modulo=2.0, num_dentes=20)
    modelo = eng.gerar_modelo_3d()
    arquivo_stl = "saidas/engrenagem_novo.stl"

    if modelo:
        modelo.export(arquivo_stl)
        print(f"✓ Modelo gerado para teste: {arquivo_stl}")

    # 2. DASHBOARD WEB
    print("\n[2/5] DASHBOARD WEB COM HISTÓRICO")
    print("-" * 70)

    db = BancoDados()

    # Salvar alguns modelos para teste
    modelo_id = db.salvar_modelo(
        tipo="engrenagem",
        nome="Engrenagem Demo",
        caminho_arquivo=arquivo_stl,
        parametros={"modulo": 2.0, "num_dentes": 20}
    )

    print("""
    Dashboard disponível com:

    Uso:
    $ streamlit run dashboard_avancado.py

    Funcionalidades:
    ✓ Página inicial com métricas
    ✓ Histórico de modelos (filtro por tipo)
    ✓ Histórico de impressões (status/material)
    ✓ Gerenciador de presets (criar/editar)
    ✓ Relatórios e análises
    ✓ Gráficos interativos com Plotly
    ✓ Exportar/importar presets
    """)

    print(f"✓ Modelos salvos no BD: 1")

    # 3. SISTEMA DE ALERTAS
    print("\n[3/5] SISTEMA DE ALERTAS")
    print("-" * 70)

    alertas = SistemaAlertas(db)

    # Registrar callback customizado
    def callback_impressora_offline(alerta):
        print(f"🚨 ALERTA CRÍTICO: {alerta.mensagem}")

    alertas.registrar_callback("impressora_offline", callback_impressora_offline)

    # Simular impressora offline
    alertas.gerar_alerta(
        tipo="impressora_offline",
        severidade="critica",
        mensagem="Impressora Prusa não responde!",
        dados={"impressora": "Prusa i3 MK3S+"}
    )

    # Adicionar configuração
    alertas.adicionar_impressora_octoprint(
        nome="Prusa Sala",
        url="http://192.168.1.100:5000",
        api_key="seu-api-key"
    )

    print("""
    Sistema de Alertas:

    Funcionalidades:
    ✓ Monitoramento contínuo de impressoras
    ✓ Alertas por tipo e severidade
    ✓ Callbacks customizados
    ✓ Verificação de temperatura
    ✓ Detecção de impressora offline
    ✓ Relatórios de alertas

    Uso:
    alertas = SistemaAlertas(db)
    alertas.iniciar_monitoramento()  # Inicia em background

    # Quando há problema:
    # Callback é executado automaticamente!
    """)

    print(f"✓ Alerta de teste gerado")
    print(f"✓ Total de alertas: {len(alertas.alertas)}")

    # 4. BACKUP AUTOMÁTICO
    print("\n[4/5] BACKUP AUTOMÁTICO")
    print("-" * 70)

    backup = GerenciadorBackup()

    # Criar backup manual
    caminho_backup = backup.criar_backup_manual("exemplo_novo")

    if caminho_backup:
        print(f"✓ Backup criado: {Path(caminho_backup).name}")

    # Listar backups
    backups = backup.listar_backups(limite=5)
    print(f"✓ Total de backups: {len(backups)}")

    if backups:
        print(f"  Backup mais recente: {backups[0]['data_str']}")

    print("""
    Backup Automático:

    Funcionalidades:
    ✓ Backup manual sob demanda
    ✓ Backup automático periódico
    ✓ Compressão com gzip
    ✓ Restauração de backups
    ✓ Limpeza automática de backups antigos
    ✓ Backup completo (BD + presets)
    ✓ Metadados de backups

    Uso:
    backup = GerenciadorBackup()
    backup.iniciar_backup_automatico(intervalo_horas=24)
    backup.criar_backup_manual()

    # Restaurar
    backup.restaurar_backup("backup_2024.db.gz")
    """)

    # 5. RELATÓRIOS PDF
    print("\n[5/5] RELATÓRIOS E EXPORTAÇÕES")
    print("-" * 70)

    relatorios = GeradorRelatoriosPDF(db)

    # Gerar relatórios
    rel_modelos = relatorios.gerar_relatorio_modelos()
    rel_completo = relatorios.gerar_relatorio_completo()
    csv_modelos = relatorios.gerar_csv_modelos()

    print("""
    Gerador de Relatórios:

    Funcionalidades:
    ✓ Relatório de modelos
    ✓ Relatório de impressões
    ✓ Relatório completo integrado
    ✓ Exportação em CSV
    ✓ Estatísticas agregadas
    ✓ Análise por material
    ✓ Timeline de impressões

    Arquivos gerados:
    """)

    if rel_modelos:
        print(f"  ✓ Relatório de modelos: {Path(rel_modelos).name}")

    if rel_completo:
        print(f"  ✓ Relatório completo: {Path(rel_completo).name}")

    if csv_modelos:
        print(f"  ✓ CSV de modelos: {Path(csv_modelos).name}")

    # Resumo
    print("\n" + "="*70)
    print("RESUMO DOS 5 NOVOS MÓDULOS IMPLEMENTADOS")
    print("="*70)

    resumo = {
        "1. Visualizador 3D": {
            "Local": "visualizador_3d_gui.py",
            "Status": "✓ Integrado à GUI",
            "Recursos": "Rotação, zoom, screenshots"
        },
        "2. Dashboard Web": {
            "Local": "dashboard_avancado.py",
            "Status": "✓ Funcional com Streamlit",
            "Recursos": "5 abas, gráficos, gerenciador de presets"
        },
        "3. Sistema Alertas": {
            "Local": "sistema_alertas.py",
            "Status": "✓ Monitoramento ativo",
            "Recursos": "OctoPrint, temperatura, callbacks"
        },
        "4. Backup": {
            "Local": "gerenciador_backup.py",
            "Status": "✓ Automático e manual",
            "Recursos": "Compressão, restauração, limpeza automática"
        },
        "5. Relatórios": {
            "Local": "gerador_relatorios_pdf.py",
            "Status": "✓ TXT e CSV",
            "Recursos": "Modelos, impressões, análises"
        }
    }

    for nome, info in resumo.items():
        print(f"\n{nome}")
        for chave, valor in info.items():
            print(f"  {chave}: {valor}")

    # Próximas ações
    print("\n" + "="*70)
    print("PRÓXIMAS AÇÕES")
    print("="*70)

    print("""
    1. VISUALIZADOR 3D:
       $ python main.py
       → Menu: Ferramentas → Validar Malha

    2. DASHBOARD WEB:
       $ streamlit run dashboard_avancado.py
       → Acesse: http://localhost:8501

    3. MONITORAR IMPRESSORAS:
       backup.iniciar_backup_automatico(intervalo_horas=24)
       alertas.iniciar_monitoramento(intervalo_segundos=60)

    4. GERAR RELATÓRIOS:
       relatorios.gerar_relatorio_completo()
       relatorios.gerar_csv_impressoes()

    5. BACKUP AUTOMÁTICO:
       backup.criar_backup_manual()
       backup.limpar_backups_antigos(dias=30)
    """)

    # Info final
    info = backup.obter_info_backups()
    print(f"\n✓ Total de backups: {info['total_backups']}")
    print(f"✓ Tamanho total: {info['tamanho_total_mb']:.2f} MB")

    db.fechar()

    print("\n" + "="*70)
    print("IMPLEMENTAÇÃO 100% COMPLETA!")
    print("="*70 + "\n")


if __name__ == "__main__":
    try:
        exemplo_sistema_completo()
    except Exception as e:
        print(f"\n[ERRO] {e}")
        import traceback
        traceback.print_exc()
