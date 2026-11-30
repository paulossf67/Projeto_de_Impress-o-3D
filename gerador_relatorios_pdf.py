"""
Gerador de Relatórios PDF - Exporta dados em formato PDF profissional

Relatórios de impressões, modelos e análises.
"""

from pathlib import Path
from datetime import datetime
from typing import List, Dict, Optional, Any
from banco_dados import BancoDados


class GeradorRelatoriosPDF:
    """Gerador de relatórios em PDF."""

    def __init__(self, banco_dados: BancoDados = None):
        """
        Args:
            banco_dados: Instância de BancoDados
        """
        self.db = banco_dados or BancoDados()
        self.caminho_saida = Path("saidas/relatorios")
        self.caminho_saida.mkdir(parents=True, exist_ok=True)

    def gerar_relatorio_modelos(self, caminho_arquivo: str = None) -> Optional[str]:
        """Gera relatório de modelos gerados."""
        try:
            if caminho_arquivo is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                caminho_arquivo = str(self.caminho_saida / f"relatorio_modelos_{timestamp}.txt")

            modelos = self.db.listar_modelos(limite=999)

            conteudo = []
            conteudo.append("="*80)
            conteudo.append("RELATÓRIO DE MODELOS 3D GERADOS")
            conteudo.append(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            conteudo.append("="*80)
            conteudo.append("")

            # Resumo
            conteudo.append("RESUMO:")
            conteudo.append(f"  Total de modelos: {len(modelos)}")

            tipos = {}
            tamanho_total = 0

            for modelo in modelos:
                tipo = modelo['tipo']
                if tipo not in tipos:
                    tipos[tipo] = 0
                tipos[tipo] += 1
                tamanho_total += modelo['tamanho_mb']

            for tipo, count in sorted(tipos.items(), key=lambda x: x[1], reverse=True):
                conteudo.append(f"  - {tipo}: {count} modelos")

            conteudo.append(f"  Tamanho total: {tamanho_total:.2f} MB")
            conteudo.append("")

            # Detalhes
            conteudo.append("DETALHES DOS MODELOS:")
            conteudo.append("-"*80)

            for modelo in sorted(modelos, key=lambda x: x['data_criacao'], reverse=True):
                conteudo.append("")
                conteudo.append(f"ID: {modelo['id']}")
                conteudo.append(f"Tipo: {modelo['tipo']}")
                conteudo.append(f"Nome: {modelo['nome']}")
                conteudo.append(f"Arquivo: {modelo['caminho_arquivo']}")
                conteudo.append(f"Tamanho: {modelo['tamanho_mb']:.2f} MB")
                conteudo.append(f"Data: {modelo['data_criacao']}")

                if modelo['descricao']:
                    conteudo.append(f"Descrição: {modelo['descricao']}")

            conteudo.append("")
            conteudo.append("="*80)

            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.write("\n".join(conteudo))

            return caminho_arquivo

        except Exception as e:
            print(f"Erro ao gerar relatório: {e}")
            return None

    def gerar_relatorio_impressoes(self, caminho_arquivo: str = None) -> Optional[str]:
        """Gera relatório de impressões realizadas."""
        try:
            if caminho_arquivo is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                caminho_arquivo = str(self.caminho_saida / f"relatorio_impressoes_{timestamp}.txt")

            impressoes = self.db.obter_historico_impressoes(limite=999)

            conteudo = []
            conteudo.append("="*80)
            conteudo.append("RELATÓRIO DE IMPRESSÕES 3D")
            conteudo.append(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            conteudo.append("="*80)
            conteudo.append("")

            # Resumo
            conteudo.append("RESUMO:")
            conteudo.append(f"  Total de impressões: {len(impressoes)}")

            status_counts = {}
            tempo_total = 0
            peso_total = 0

            for imp in impressoes:
                status = imp['status']
                if status not in status_counts:
                    status_counts[status] = 0
                status_counts[status] += 1

                if imp['tempo_horas']:
                    tempo_total += imp['tempo_horas']
                if imp['peso_gramas']:
                    peso_total += imp['peso_gramas']

            for status, count in sorted(status_counts.items(), key=lambda x: x[1], reverse=True):
                conteudo.append(f"  - {status}: {count}")

            conteudo.append(f"  Tempo total: {tempo_total:.2f} horas")
            conteudo.append(f"  Peso total impresso: {peso_total:.2f} gramas")
            conteudo.append("")

            # Análise por material
            if any(imp['material'] for imp in impressoes):
                conteudo.append("RESUMO POR MATERIAL:")

                material_stats = {}

                for imp in impressoes:
                    if imp['material']:
                        if imp['material'] not in material_stats:
                            material_stats[imp['material']] = {
                                'count': 0,
                                'tempo': 0,
                                'peso': 0
                            }

                        material_stats[imp['material']]['count'] += 1

                        if imp['tempo_horas']:
                            material_stats[imp['material']]['tempo'] += imp['tempo_horas']
                        if imp['peso_gramas']:
                            material_stats[imp['material']]['peso'] += imp['peso_gramas']

                for material, stats in sorted(material_stats.items()):
                    conteudo.append(f"  {material}:")
                    conteudo.append(f"    - Impressões: {stats['count']}")
                    conteudo.append(f"    - Tempo: {stats['tempo']:.2f}h")
                    conteudo.append(f"    - Peso: {stats['peso']:.2f}g")

                conteudo.append("")

            # Detalhes
            conteudo.append("DETALHES DAS IMPRESSÕES:")
            conteudo.append("-"*80)

            for imp in sorted(impressoes, key=lambda x: x['data_inicio'], reverse=True):
                conteudo.append("")
                conteudo.append(f"ID: {imp['id']}")
                conteudo.append(f"Modelo ID: {imp['modelo_id']}")
                conteudo.append(f"Status: {imp['status']}")
                conteudo.append(f"Data Início: {imp['data_inicio']}")

                if imp['data_fim']:
                    conteudo.append(f"Data Fim: {imp['data_fim']}")

                if imp['tempo_horas']:
                    conteudo.append(f"Tempo: {imp['tempo_horas']:.2f} horas")

                if imp['peso_gramas']:
                    conteudo.append(f"Peso: {imp['peso_gramas']:.2f} gramas")

                if imp['material']:
                    conteudo.append(f"Material: {imp['material']}")

                if imp['impressora']:
                    conteudo.append(f"Impressora: {imp['impressora']}")

                if imp['notas']:
                    conteudo.append(f"Notas: {imp['notas']}")

            conteudo.append("")
            conteudo.append("="*80)

            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.write("\n".join(conteudo))

            return caminho_arquivo

        except Exception as e:
            print(f"Erro ao gerar relatório: {e}")
            return None

    def gerar_relatorio_completo(self, caminho_arquivo: str = None) -> Optional[str]:
        """Gera relatório completo integrado."""
        try:
            if caminho_arquivo is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                caminho_arquivo = str(self.caminho_saida / f"relatorio_completo_{timestamp}.txt")

            stats = self.db.obter_estatisticas()
            modelos = self.db.listar_modelos()
            impressoes = self.db.obter_historico_impressoes()

            conteudo = []
            conteudo.append("="*80)
            conteudo.append("RELATÓRIO COMPLETO - SISTEMA DE IMPRESSÃO 3D")
            conteudo.append(f"Data: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}")
            conteudo.append("="*80)
            conteudo.append("")

            # 1. Estatísticas Gerais
            conteudo.append("1. ESTATÍSTICAS GERAIS:")
            conteudo.append(f"  Total de modelos: {stats['total_modelos']}")
            conteudo.append(f"  Total de impressões: {stats['total_impressoes']}")
            conteudo.append(f"  Impressões concluídas: {stats['impressoes_concluidas']}")
            taxa_sucesso = (
                (stats['impressoes_concluidas'] / stats['total_impressoes'] * 100)
                if stats['total_impressoes'] > 0
                else 0
            )
            conteudo.append(f"  Taxa de sucesso: {taxa_sucesso:.1f}%")
            conteudo.append(f"  Espaço total: {stats['tamanho_total_mb']:.2f} MB")
            conteudo.append(f"  Tempo total de impressão: {stats['tempo_impressao_total_horas']:.1f} horas")
            conteudo.append("")

            # 2. Modelos mais usados
            conteudo.append("2. TIPOS DE MODELOS:")
            tipo_counts = {}
            for modelo in modelos:
                tipo = modelo['tipo']
                tipo_counts[tipo] = tipo_counts.get(tipo, 0) + 1

            for tipo, count in sorted(tipo_counts.items(), key=lambda x: x[1], reverse=True):
                conteudo.append(f"  - {tipo}: {count}")
            conteudo.append("")

            # 3. Materiais mais usados
            conteudo.append("3. MATERIAIS UTILIZADOS:")
            material_counts = {}
            for imp in impressoes:
                if imp['material']:
                    material = imp['material']
                    material_counts[material] = material_counts.get(material, 0) + 1

            if material_counts:
                for material, count in sorted(material_counts.items(), key=lambda x: x[1], reverse=True):
                    conteudo.append(f"  - {material}: {count} impressões")
            else:
                conteudo.append("  (Nenhum material registrado)")
            conteudo.append("")

            # 4. Modelos Recentes
            conteudo.append("4. MODELOS RECENTES (últimos 5):")
            for modelo in modelos[:5]:
                conteudo.append(f"  - {modelo['nome']} ({modelo['tipo']}) - {modelo['data_criacao']}")
            conteudo.append("")

            # 5. Impressões Recentes
            conteudo.append("5. IMPRESSÕES RECENTES (últimas 5):")
            for imp in impressoes[:5]:
                status = imp['status']
                tempo = f"{imp['tempo_horas']:.1f}h" if imp['tempo_horas'] else "pendente"
                conteudo.append(f"  - ID {imp['modelo_id']} [{status}] {tempo}")
            conteudo.append("")

            conteudo.append("="*80)
            conteudo.append("FIM DO RELATÓRIO")
            conteudo.append("="*80)

            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.write("\n".join(conteudo))

            return caminho_arquivo

        except Exception as e:
            print(f"Erro ao gerar relatório: {e}")
            return None

    def gerar_csv_modelos(self, caminho_arquivo: str = None) -> Optional[str]:
        """Exporta modelos em CSV."""
        try:
            if caminho_arquivo is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                caminho_arquivo = str(self.caminho_saida / f"modelos_{timestamp}.csv")

            modelos = self.db.listar_modelos(limite=999)

            linhas = ["ID,Tipo,Nome,Tamanho MB,Data Criacao"]

            for modelo in modelos:
                linha = f"{modelo['id']},{modelo['tipo']},\"{modelo['nome']}\",{modelo['tamanho_mb']:.2f},{modelo['data_criacao']}"
                linhas.append(linha)

            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.write("\n".join(linhas))

            return caminho_arquivo

        except Exception as e:
            print(f"Erro ao gerar CSV: {e}")
            return None

    def gerar_csv_impressoes(self, caminho_arquivo: str = None) -> Optional[str]:
        """Exporta impressões em CSV."""
        try:
            if caminho_arquivo is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                caminho_arquivo = str(self.caminho_saida / f"impressoes_{timestamp}.csv")

            impressoes = self.db.obter_historico_impressoes(limite=999)

            linhas = ["ID,Modelo ID,Status,Data Inicio,Data Fim,Tempo Horas,Peso Gramas,Material,Impressora"]

            for imp in impressoes:
                linha = f"{imp['id']},{imp['modelo_id']},{imp['status']},\"{imp['data_inicio']}\",\"{imp['data_fim'] or ''}\",{imp['tempo_horas'] or ''},\"{imp['peso_gramas'] or ''}\",\"{imp['material'] or ''}\",\"{imp['impressora'] or ''}\""
                linhas.append(linha)

            with open(caminho_arquivo, 'w', encoding='utf-8') as f:
                f.write("\n".join(linhas))

            return caminho_arquivo

        except Exception as e:
            print(f"Erro ao gerar CSV: {e}")
            return None

    def listar_relatorios(self, limite: int = 50) -> List[Dict[str, Any]]:
        """Lista relatórios gerados."""
        relatorios = []

        for arquivo in sorted(self.caminho_saida.glob("*.txt"), reverse=True)[:limite]:
            stats = arquivo.stat()
            relatorios.append({
                "nome": arquivo.name,
                "caminho": str(arquivo),
                "tamanho_kb": stats.st_size / 1024,
                "data": datetime.fromtimestamp(stats.st_mtime)
            })

        return relatorios
