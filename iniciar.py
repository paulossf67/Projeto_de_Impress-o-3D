"""
Launcher Principal - Sistema de Impresso 3D

Menu interativo para escolher como usar o sistema.

Uso:
    python iniciar.py
"""

import os
import sys
import subprocess
from pathlib import Path


def limpar_tela():
    """Limpa a tela do terminal."""
    os.system('cls' if os.name == 'nt' else 'clear')


def exibir_menu():
    """Exibe o menu principal."""

    limpar_tela()

    print("""

                                                                              
               SISTEMA DE IMPRESSO 3D - MENU PRINCIPAL v1.0                
                                                                              
                    Escolha como voc quer usar o sistema                   
                                                                              


[1] CLI - Linha de Comando
    Uso rpido via terminal
    Exemplo: python -m interface.cli engrenagem gerar-engrenagem --dentes 20

[2] IA - Chat com Claude
    Conversa natural com assistente
    Descreve o que quer, o sistema gera automaticamente
    REQUER: Chave de API ANTHROPIC_API_KEY

[3] DASHBOARD - Interface Web
    Interface visual bonita e intuitiva
    Acesso via navegador (localhost:8501)
    Melhor para visualizao

[4] PROCESSAMENTO EM BATCH
    Assistente autnomo que processa fila de requisies
    Ideal para mltiplas impresses

[5] TESTES
    Executar testes do sistema
    Valida todas as funcionalidades

[6] DOCUMENTAO
    Abrir guias e documentao

[0] SAIR


""")


def opcao_1_cli():
    """CLI - Linha de Comando."""

    limpar_tela()

    print("""

                           INTERFACE CLI                                     


Exemplos de uso:

[1] Engrenagem
    python -m interface.cli engrenagem gerar-engrenagem --dentes 20

[2] Etiqueta
    python -m interface.cli texto gerar-etiqueta --texto "MINHA ETIQUETA"

[3] Foto para Relevo
    python -m interface.cli relevo gerar-relevo foto.jpg --tipo lithophane

[4] Validar Modelo
    python -m interface.cli malha validar arquivo.stl

[5] Ver todos os comandos
    python -m interface.cli --help

Escolha uma opo (1-5) ou Enter para voltar: """)

    escolha = input().strip()

    if escolha == "1":
        print("\nGerando engrenagem...")
        os.system("python -m interface.cli engrenagem gerar-engrenagem --dentes 20 --saida saidas/engrenagem_cli.stl")
    elif escolha == "2":
        print("\nGerando etiqueta...")
        os.system("python -m interface.cli texto gerar-etiqueta --texto 'TESTE_CLI' --saida saidas/etiqueta_cli.stl")
    elif escolha == "5":
        os.system("python -m interface.cli --help")

    input("\nPressione Enter para voltar ao menu...")


def opcao_2_ia():
    """IA - Chat com Claude."""

    limpar_tela()

    api_key = os.getenv("ANTHROPIC_API_KEY")

    if not api_key:
        print("""

                         ASSISTENTE IA - CONFIGURAO                        


[ERRO] Varivel ANTHROPIC_API_KEY no est configurada!

Para usar o assistente IA, voc precisa:

1. Obter uma chave de API em: https://console.anthropic.com
2. Configurar a varivel de ambiente:

   Windows (PowerShell):
   $env:ANTHROPIC_API_KEY = 'sua-chave-aqui'

   Linux/Mac:
   export ANTHROPIC_API_KEY=sua-chave-aqui

3. Reiniciar o terminal

Depois, execute novamente este programa.
""")
        input("\nPressione Enter para voltar...")
        return

    print("""

                      ASSISTENTE IA COM CLAUDE                               


Iniciando chat interativo...

Exemplo de conversa:
  Voc: "Uma engrenagem de 25 dentes com mdulo 2.5"
  IA: "Vou criar para voc..."
      [Executa: gerar_engrenagem]
      "Pronto! Engrenagem gerada: engrenagem.stl"

Digite suas requisies em linguagem natural. Digite "sair" para encerrar.
""")

    input("\nPressione Enter para iniciar o chat...")

    os.system("python assistente_ia.py")


def opcao_3_dashboard():
    """Dashboard - Interface Web."""

    limpar_tela()

    print("""

                      DASHBOARD WEB - STREAMLIT                              


[VERIFICANDO] Dependncias necessrias...
""")

    # Verifica se streamlit est instalado
    try:
        import streamlit
        print("[OK] Streamlit instalado")
    except ImportError:
        print("[!] Streamlit no instalado. Instalando...")
        os.system("pip install streamlit plotly -q")

    print("""
[INICIANDO] Servidor Streamlit...

A interface abrir em: http://localhost:8501

Funcionalidades:
   Gerar engrenagens
   Criar texto 3D
   Converter fotos em relevo
   Validar e simplificar malhas
   Download direto de arquivos

Pressione Ctrl+C para parar o servidor.
""")

    input("\nPressione Enter para iniciar...")

    os.system("streamlit run dashboard_streamlit.py")


def opcao_4_batch():
    """Processamento em Batch."""

    limpar_tela()

    print("""

                   ASSISTENTE AUTNOMO - BATCH PROCESSING                    


O assistente autnomo:
   Roda continuamente
   Processa fila de requisies
   Salva configuraes
   Gera logs completos

Exemplos de requisies:
  - Engrenagem: {"tipo": "engrenagem", "parametros": {"modulo": 2, "num_dentes": 20}}
  - Texto: {"tipo": "texto", "parametros": {"texto": "HELLO", "tamanho": 20}}
  - Etiqueta: {"tipo": "etiqueta", "parametros": {"texto": "LABEL"}}

A fila  salva em: saidas/fila_requisicoes.json
""")

    input("\nPressione Enter para iniciar o assistente autnomo...")

    os.system("python assistente_autonomo.py")


def opcao_5_testes():
    """Executar Testes."""

    limpar_tela()

    print("""

                           TESTES DO SISTEMA                                 


[1] Teste Rpido (5 minutos)
    Valida funcionalidades principais

[2] Teste Completo (10+ minutos)
    15+ testes automatizados
    Gera relatrio detalhado

[3] Exemplos Prticos
    6 exemplos de uso do sistema

[4] Teste MCP
    Exemplos de uso do servidor MCP

Escolha (1-4) ou Enter para voltar: """)

    escolha = input().strip()

    if escolha == "1":
        print("\nExecutando teste rpido...")
        os.system("python teste_completo.py")
    elif escolha == "2":
        print("\nExecutando teste completo...")
        os.system("python teste_completo.py")
    elif escolha == "3":
        print("\nExecutando exemplos...")
        os.system("python exemplos/exemplo_completo.py")
    elif escolha == "4":
        print("\nExecutando exemplos MCP...")
        os.system("python exemplo_mcp.py")

    input("\nPressione Enter para voltar...")


def opcao_6_docs():
    """Documentao."""

    limpar_tela()

    docs = {
        "1": ("COMECE_AQUI.md", "Ponto de entrada - comece aqui!"),
        "2": ("README.md", "Documentao completa"),
        "3": ("GUIA_RAPIDO.md", "Quick start - 5 minutos"),
        "4": ("INTEGRACAO_IA.md", "Como integrar com IA"),
        "5": ("FASE2_SUMARIO.md", "Resumo das novas funcionalidades"),
        "6": ("STATUS.md", "Status do projeto"),
    }

    print("""

                         DOCUMENTAO                                        

""")

    for num, (arquivo, desc) in docs.items():
        print(f"[{num}] {arquivo:<30} - {desc}")

    print("\n[0] Voltar")

    print("\nEscolha (0-6): ", end="")
    escolha = input().strip()

    if escolha in docs:
        arquivo = docs[escolha][0]
        print(f"\nAbrindo {arquivo}...\n")

        try:
            with open(arquivo, 'r', encoding='utf-8') as f:
                conteudo = f.read()

            # Exibe em paginado
            linhas = conteudo.split('\n')
            for i, linha in enumerate(linhas):
                print(linha)
                if (i + 1) % 30 == 0 and i < len(linhas) - 1:
                    print("\n[Enter para continuar...]")
                    input()

        except FileNotFoundError:
            print(f"[ERRO] Arquivo no encontrado: {arquivo}")

        input("\n\nPressione Enter para voltar...")


def menu_principal():
    """Loop principal do menu."""

    while True:
        exibir_menu()

        print("Escolha uma opo (0-6): ", end="")
        opcao = input().strip()

        if opcao == "0":
            print("\nAt logo!\n")
            break
        elif opcao == "1":
            opcao_1_cli()
        elif opcao == "2":
            opcao_2_ia()
        elif opcao == "3":
            opcao_3_dashboard()
        elif opcao == "4":
            opcao_4_batch()
        elif opcao == "5":
            opcao_5_testes()
        elif opcao == "6":
            opcao_6_docs()
        else:
            print("\n[ERRO] Opo invlida. Tente novamente.")
            input("Pressione Enter...")


if __name__ == "__main__":
    try:
        menu_principal()
    except KeyboardInterrupt:
        print("\n\nEncerrando...\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n[ERRO] {e}\n")
        sys.exit(1)
