"""
Assistente IA em Tempo Real com Claude API.

Permite conversa natural com o sistema de impressão 3D.
O usuário descreve o que quer, o assistente gera o modelo.

Uso:
    python assistente_ia.py

Requer:
    - Chave de API Anthropic em ANTHROPIC_API_KEY
"""

import os
import sys
import json
from pathlib import Path
from datetime import datetime

sys.path.insert(0, str(Path(__file__).parent))

try:
    from anthropic import Anthropic
except ImportError:
    print("❌ Erro: anthropic não está instalado")
    print("   Instale com: pip install anthropic")
    sys.exit(1)

from mcp_server import executar_ferramenta, listar_ferramentas


class AssistenteImpressao3D:
    """Assistente IA para impressão 3D com Claude."""

    def __init__(self, api_key=None):
        """
        Inicializa o assistente.

        Args:
            api_key: Chave de API (default: ANTHROPIC_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")

        if not self.api_key:
            raise ValueError(
                "Chave de API não encontrada!\n"
                "Configure com: export ANTHROPIC_API_KEY=sk-ant-...\n"
                "ou passe como argumento"
            )

        self.client = Anthropic(api_key=self.api_key)
        self.conversacao = []
        self.historico_modelos = []
        self.ferramentas = listar_ferramentas()

        # Preparar diretório de saída
        Path("saidas").mkdir(exist_ok=True)
        Path("saidas/modelos_ia").mkdir(exist_ok=True)

    def _sistema_prompt(self) -> str:
        """Retorna o prompt de sistema para o assistente."""
        return """Você é um assistente especialista em impressão 3D e modelagem 3D.

Sua função é ajudar o usuário a criar modelos 3D para impressão, interpretando
descrições em linguagem natural e convertendo em geometrias precisas.

IMPORTANTES:
1. Sempre use as ferramentas disponíveis para gerar modelos
2. Faça perguntas clarificadoras se a solicitação for vaga
3. Explique os parâmetros técnicos (módulo, dentes, escala, etc)
4. Dê dicas de impressão em FDM (folga, suporte, orientação)
5. Valide os resultados antes de entregar
6. Se um modelo gerar erro, tente com parâmetros diferentes
7. Seja proativo em sugerir otimizações

LIMITAÇÕES:
- Engrenagens: até 100 dentes, módulo até 10
- Texto: até 50 caracteres por etiqueta
- Fotos: resolução máx 300px (simplifica automaticamente)
- Malhas: simplifica para evitar arquivos grandes

FLUXO TÍPICO:
1. Entenda o que o usuário precisa
2. Sugira parâmetros apropriados
3. Use ferramenta para gerar
4. Valide e explique o resultado
5. Ofereça ajustes se necessário

Sempre seja conciso mas completo. Respeite a precisão técnica."""

    def processar_ferramenta(self, nome: str, parametros: dict):
        """
        Executa uma ferramenta e retorna o resultado.

        Args:
            nome: Nome da ferramenta
            parametros: Dicionário de parâmetros

        Returns:
            Resultado da ferramenta
        """
        print(f"\n⚙️  Executando: {nome}")

        resultado = executar_ferramenta(nome, parametros)

        if resultado.get("sucesso"):
            print(f"✅ Sucesso: {resultado.get('mensagem', 'Pronto')}")

            # Registra arquivo gerado
            if "arquivo" in resultado:
                self.historico_modelos.append({
                    "timestamp": datetime.now().isoformat(),
                    "ferramenta": nome,
                    "arquivo": resultado.get("arquivo"),
                    "parametros": parametros
                })
        else:
            print(f"❌ Erro: {resultado.get('erro')}")

        return resultado

    def conversar(self):
        """Loop principal de conversa com o usuário."""
        print("\n" + "="*70)
        print("🤖 ASSISTENTE DE IMPRESSÃO 3D COM IA")
        print("="*70)
        print("\n💡 Dicas:")
        print("  • Descreva o que quer em linguagem natural")
        print("  • Exemplos: 'Uma engrenagem de 20 dentes'")
        print("  •          'Etiqueta que diz PRODUTO_A em 100x50mm'")
        print("  •          'Converta essa foto em lithophane'")
        print("  • Digite 'sair' para encerrar")
        print("  • Digite 'historico' para ver modelos gerados")
        print("  • Digite 'limpar' para limpar conversação")
        print("\n" + "="*70 + "\n")

        while True:
            try:
                # Entrada do usuário
                pedido = input("👤 Você: ").strip()

                if not pedido:
                    continue

                # Comandos especiais
                if pedido.lower() == "sair":
                    self._salvar_historico()
                    print("\n👋 Até logo!")
                    break

                if pedido.lower() == "historico":
                    self._exibir_historico()
                    continue

                if pedido.lower() == "limpar":
                    self.conversacao = []
                    print("🗑️  Conversação limpa")
                    continue

                if pedido.lower() == "ferramentas":
                    self._listar_ferramentas_disponiveis()
                    continue

                # Adiciona à conversação
                self.conversacao.append({
                    "role": "user",
                    "content": pedido
                })

                # Processa com Claude
                self._processar_com_claude()

            except KeyboardInterrupt:
                print("\n\n👋 Encerrado pelo usuário")
                self._salvar_historico()
                break
            except Exception as e:
                print(f"\n❌ Erro: {e}")
                # Continua conversação mesmo com erro

    def _processar_com_claude(self):
        """Processa a requisição com Claude."""

        # Faz requisição
        resposta = self.client.messages.create(
            model="claude-opus-5-5",
            max_tokens=4096,
            system=self._sistema_prompt(),
            tools=self.ferramentas,
            messages=self.conversacao
        )

        # Processa resposta
        texto_resposta = ""
        assistente_content = []
        continuar_loop = True

        for bloco in resposta.content:
            assistente_content.append(bloco)

            if hasattr(bloco, 'text'):
                texto_resposta += bloco.text

            elif bloco.type == "tool_use":
                # Executa ferramenta
                try:
                    resultado = self.processar_ferramenta(bloco.name, bloco.input)

                    # Envia resultado de volta para Claude
                    self.conversacao.append({
                        "role": "assistant",
                        "content": assistente_content
                    })

                    self.conversacao.append({
                        "role": "user",
                        "content": [
                            {
                                "type": "tool_result",
                                "tool_use_id": bloco.id,
                                "content": json.dumps(resultado, ensure_ascii=False)
                            }
                        ]
                    })

                    # Processa próxima mensagem
                    resposta_seguinte = self.client.messages.create(
                        model="claude-opus-5-5",
                        max_tokens=2048,
                        system=self._sistema_prompt(),
                        tools=self.ferramentas,
                        messages=self.conversacao
                    )

                    # Extrai texto final
                    for bloco2 in resposta_seguinte.content:
                        if hasattr(bloco2, 'text'):
                            texto_resposta += "\n" + bloco2.text

                except Exception as e:
                    print(f"❌ Erro ao processar ferramenta: {e}")

        # Exibe resposta
        if texto_resposta.strip():
            print(f"\n🤖 Assistente: {texto_resposta}\n")

        # Adiciona à conversação
        if assistente_content:
            self.conversacao.append({
                "role": "assistant",
                "content": assistente_content
            })

    def _listar_ferramentas_disponiveis(self):
        """Lista todas as ferramentas disponíveis."""
        print("\n📋 FERRAMENTAS DISPONÍVEIS:\n")

        for i, ferramenta in enumerate(self.ferramentas, 1):
            print(f"{i}. {ferramenta['name']}")
            print(f"   {ferramenta['description']}")
            params = ferramenta['inputSchema']['properties']
            print(f"   Parâmetros: {', '.join(params.keys())}\n")

    def _exibir_historico(self):
        """Exibe histórico de modelos gerados."""
        if not self.historico_modelos:
            print("\n📁 Nenhum modelo foi gerado ainda")
            return

        print("\n📁 MODELOS GERADOS:\n")

        for i, modelo in enumerate(self.historico_modelos, 1):
            print(f"{i}. {modelo['arquivo']}")
            print(f"   Ferramenta: {modelo['ferramenta']}")
            print(f"   Data/Hora: {modelo['timestamp']}")
            print()

    def _salvar_historico(self):
        """Salva histórico em arquivo JSON."""
        if not self.historico_modelos:
            return

        arquivo_historico = "saidas/modelos_ia/historico.json"

        with open(arquivo_historico, 'w', encoding='utf-8') as f:
            json.dump({
                "timestamp": datetime.now().isoformat(),
                "total_modelos": len(self.historico_modelos),
                "modelos": self.historico_modelos
            }, f, indent=2, ensure_ascii=False)

        print(f"\n💾 Histórico salvo: {arquivo_historico}")


def main():
    """Função principal."""

    print("\n" + "="*70)
    print("🚀 INICIANDO ASSISTENTE DE IMPRESSÃO 3D COM IA")
    print("="*70)

    try:
        # Verifica chave de API
        if not os.getenv("ANTHROPIC_API_KEY"):
            print("\n⚠️  AVISO: Variável ANTHROPIC_API_KEY não está definida")
            print("\nPara usar este assistente, configure sua chave de API:")
            print("  Windows (PowerShell):")
            print("    $env:ANTHROPIC_API_KEY = 'sua-chave-aqui'")
            print("\n  Linux/Mac:")
            print("    export ANTHROPIC_API_KEY=sua-chave-aqui")
            print("\n  Ou no código:")
            print("    assistente = AssistenteImpressao3D(api_key='sua-chave')")
            print("\nObtendo chave em: https://console.anthropic.com")
            sys.exit(1)

        # Cria assistente
        assistente = AssistenteImpressao3D()

        # Inicia conversação
        assistente.conversar()

    except KeyError as e:
        print(f"\n❌ Erro de API: {e}")
        print("Verifique sua chave de API")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
