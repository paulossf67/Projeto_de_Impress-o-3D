"""
Machine Learning - Otimização de Impressões

Usa histórico para:
- Prever tempo de impressão
- Detectar padrões de falha
- Recomendar parâmetros
- Estimar peso do objeto
"""

import numpy as np
from pathlib import Path
from typing import List, Dict, Optional, Tuple, Any
from datetime import datetime
from banco_dados import BancoDados
import json


class PreditorTempoImpressao:
    """Prediz tempo de impressão com base em histórico."""

    def __init__(self, banco_dados: BancoDados = None):
        """
        Args:
            banco_dados: Instância de BancoDados
        """
        self.db = banco_dados or BancoDados()
        self.modelo_treinado = False
        self.parametros_modelo = {}
        self.treinar()

    def _extrair_features(self, modelo: Dict[str, Any]) -> Optional[List[float]]:
        """Extrai features do modelo."""
        try:
            params = json.loads(modelo.get('parametros', '{}'))
            tamanho_mb = modelo.get('tamanho_mb', 0)

            features = [
                tamanho_mb,
                params.get('modulo', 2.0) if 'modulo' in params else 2.0,
                params.get('num_dentes', 20) if 'num_dentes' in params else 20,
                params.get('tamanho', 20) if 'tamanho' in params else 20,
            ]

            return features
        except:
            return None

    def treinar(self):
        """Treina modelo com dados históricos."""
        try:
            impressoes = self.db.obter_historico_impressoes(limite=999)

            if not impressoes or len(impressoes) < 5:
                return False

            X = []
            y = []

            for imp in impressoes:
                if not imp.get('tempo_horas') or imp['tempo_horas'] <= 0:
                    continue

                modelo = self.db.obter_modelo(imp['modelo_id'])

                if not modelo:
                    continue

                features = self._extrair_features(modelo)

                if features:
                    X.append(features)
                    y.append(imp['tempo_horas'])

            if len(X) < 5:
                return False

            X = np.array(X)
            y = np.array(y)

            # Regressão linear simples
            self.parametros_modelo['media'] = np.mean(y)
            self.parametros_modelo['desvio'] = np.std(y)

            # Correlação de tamanho com tempo
            self.parametros_modelo['correlacao_tamanho'] = np.corrcoef(X[:, 0], y)[0, 1]

            self.modelo_treinado = True

            return True

        except Exception as e:
            print(f"Erro ao treinar modelo: {e}")
            return False

    def prever_tempo(self, tamanho_mb: float, num_dentes: int = 20,
                    modulo: float = 2.0) -> Dict[str, float]:
        """
        Prediz tempo de impressão.

        Args:
            tamanho_mb: Tamanho do arquivo STL em MB
            num_dentes: Número de dentes (se engrenagem)
            modulo: Módulo (se engrenagem)

        Returns:
            Dicionário com predição
        """
        if not self.modelo_treinado:
            return {
                "tempo_estimado_horas": None,
                "intervalo_confianca": (None, None),
                "confianca_predicao": 0.0
            }

        try:
            media = self.parametros_modelo.get('media', 2.0)
            desvio = self.parametros_modelo.get('desvio', 1.0)

            # Modelo simples: tempo cresce com tamanho
            tempo_base = media + (tamanho_mb * 0.5)

            # Ajustar por complexidade
            if num_dentes > 30:
                tempo_base *= 1.2
            if modulo < 1.5:
                tempo_base *= 1.1

            margem_erro = desvio

            confianca = max(0.5, min(1.0, 1.0 - (abs(tamanho_mb - 5) / 50)))

            return {
                "tempo_estimado_horas": max(0.5, tempo_base),
                "intervalo_confianca": (
                    max(0.1, tempo_base - margem_erro),
                    tempo_base + margem_erro
                ),
                "confianca_predicao": confianca
            }

        except Exception as e:
            print(f"Erro na predição: {e}")
            return {
                "tempo_estimado_horas": None,
                "intervalo_confianca": (None, None),
                "confianca_predicao": 0.0
            }


class DetectorFalhas:
    """Detecta padrões de falha em impressões."""

    def __init__(self, banco_dados: BancoDados = None):
        """
        Args:
            banco_dados: Instância de BancoDados
        """
        self.db = banco_dados or BancoDados()
        self.padroes_falha = {}
        self._analisar_padroes()

    def _analisar_padroes(self):
        """Analisa padrões de falha no histórico."""
        try:
            impressoes = self.db.obter_historico_impressoes(limite=999)

            for imp in impressoes:
                if imp['status'] == 'falhou':
                    material = imp.get('material', 'desconhecido')
                    impressora = imp.get('impressora', 'desconhecida')

                    chave = f"{material}_{impressora}"

                    if chave not in self.padroes_falha:
                        self.padroes_falha[chave] = {
                            "total_falhas": 0,
                            "total_tentativas": 0
                        }

                    self.padroes_falha[chave]['total_falhas'] += 1
                    self.padroes_falha[chave]['total_tentativas'] += 1

        except Exception as e:
            print(f"Erro ao analisar padrões: {e}")

    def detectar_risco(self, material: str, impressora: str) -> Dict[str, Any]:
        """
        Detecta risco de falha para combinação material/impressora.

        Args:
            material: Material (PLA, PETG, ABS, etc)
            impressora: Nome da impressora

        Returns:
            Dicionário com análise de risco
        """
        chave = f"{material}_{impressora}"

        padroes = self.padroes_falha.get(chave)

        if not padroes or padroes['total_tentativas'] < 5:
            return {
                "risco_falha": 0.0,
                "recomendacao": "Sem dados suficientes (menos de 5 tentativas)",
                "historico": f"0 falhas em 0 tentativas"
            }

        taxa_falha = padroes['total_falhas'] / padroes['total_tentativas']

        if taxa_falha > 0.3:
            recomendacao = f"⚠️ ALTO RISCO ({taxa_falha*100:.0f}% de falha)"
        elif taxa_falha > 0.1:
            recomendacao = f"⚠️ MÉDIO RISCO ({taxa_falha*100:.0f}% de falha)"
        else:
            recomendacao = f"✓ BAIXO RISCO ({taxa_falha*100:.0f}% de falha)"

        return {
            "risco_falha": taxa_falha,
            "recomendacao": recomendacao,
            "historico": f"{padroes['total_falhas']} falhas em {padroes['total_tentativas']} tentativas"
        }


class RecomendadorParametros:
    """Recomenda parâmetros de impressão otimizados."""

    def __init__(self, banco_dados: BancoDados = None):
        """
        Args:
            banco_dados: Instância de BancoDados
        """
        self.db = banco_dados or BancoDados()
        self.parametros_otimos = {}
        self._calcular_otimos()

    def _calcular_otimos(self):
        """Calcula parâmetros ótimos a partir do histórico."""
        try:
            modelos = self.db.listar_modelos(limite=999)

            for modelo in modelos:
                tipo = modelo.get('tipo')

                if tipo not in self.parametros_otimos:
                    self.parametros_otimos[tipo] = {
                        "sucesso_count": 0,
                        "tempo_total": 0,
                        "parametros_coletados": []
                    }

                try:
                    params = json.loads(modelo.get('parametros', '{}'))
                    self.parametros_otimos[tipo]['parametros_coletados'].append(params)
                except:
                    pass

        except Exception as e:
            print(f"Erro ao calcular ótimos: {e}")

    def recomendar(self, tipo: str) -> Dict[str, Any]:
        """
        Recomenda parâmetros para tipo de modelo.

        Args:
            tipo: Tipo de modelo (engrenagem, texto, relevo)

        Returns:
            Dicionário com recomendações
        """
        otimos = self.parametros_otimos.get(tipo)

        if not otimos or not otimos['parametros_coletados']:
            return {
                "recomendacao": "Sem dados históricos",
                "parametros": self._parametros_padrao(tipo)
            }

        params_lista = otimos['parametros_coletados']

        recomendacao = {}

        # Encontrar parâmetros mais comuns
        if tipo == "engrenagem":
            modulos = [p.get('modulo', 2.0) for p in params_lista if 'modulo' in p]
            dentes_lista = [p.get('num_dentes', 20) for p in params_lista if 'num_dentes' in p]

            if modulos and dentes_lista:
                recomendacao = {
                    "modulo": np.median(modulos),
                    "num_dentes": int(np.median(dentes_lista))
                }

        elif tipo == "texto":
            tamanhos = [p.get('tamanho', 20) for p in params_lista if 'tamanho' in p]
            alturas = [p.get('altura', 5) for p in params_lista if 'altura' in p]

            if tamanhos and alturas:
                recomendacao = {
                    "tamanho": np.median(tamanhos),
                    "altura": np.median(alturas)
                }

        if not recomendacao:
            recomendacao = self._parametros_padrao(tipo)

        return {
            "recomendacao": f"Baseado em {len(params_lista)} impressões anteriores",
            "parametros": recomendacao,
            "confianca": min(1.0, len(params_lista) / 10)
        }

    @staticmethod
    def _parametros_padrao(tipo: str) -> Dict[str, float]:
        """Retorna parâmetros padrão por tipo."""
        padroes = {
            "engrenagem": {
                "modulo": 2.0,
                "num_dentes": 20,
                "angulo_pressao": 20,
                "profundidade": 5,
                "face_width": 10
            },
            "texto": {
                "tamanho": 20,
                "altura": 5
            },
            "relevo": {
                "escala_altura": 10,
                "resolucao": 150
            }
        }

        return padroes.get(tipo, {})


class EstimadorPeso:
    """Estima peso do objeto impresso."""

    def __init__(self):
        """Inicializa com densidades de materiais."""
        self.densidades = {
            "PLA": 1.24,
            "PETG": 1.27,
            "ABS": 1.04,
            "TPU": 1.21,
            "Nylon": 1.14,
            "ASA": 1.07,
            "PC": 1.20
        }

    def estimar_peso(self, volume_mm3: float, material: str = "PLA") -> float:
        """
        Estima peso do objeto.

        Args:
            volume_mm3: Volume em mm³
            material: Material do filamento

        Returns:
            Peso em gramas
        """
        densidade = self.densidades.get(material, 1.24)

        volume_cm3 = volume_mm3 / 1000
        peso_gramas = volume_cm3 * densidade

        # Adicionar 5% por suporte
        peso_total = peso_gramas * 1.05

        return peso_total

    def calcular_custo(self, peso_gramas: float, preco_kg: float = 20.0) -> float:
        """
        Calcula custo de filamento.

        Args:
            peso_gramas: Peso do objeto
            preco_kg: Preço por kg

        Returns:
            Custo em reais
        """
        peso_kg = peso_gramas / 1000
        custo = peso_kg * preco_kg

        return custo


class AnalisadorSistema:
    """Analisa sistema geral."""

    def __init__(self, banco_dados: BancoDados = None):
        """
        Args:
            banco_dados: Instância de BancoDados
        """
        self.db = banco_dados or BancoDados()
        self.preditor = PreditorTempoImpressao(banco_dados)
        self.detector = DetectorFalhas(banco_dados)
        self.recomendador = RecomendadorParametros(banco_dados)
        self.estimador = EstimadorPeso()

    def analise_completa(self) -> Dict[str, Any]:
        """Realiza análise completa do sistema."""
        try:
            stats = self.db.obter_estatisticas()

            return {
                "data": datetime.now().isoformat(),
                "estatisticas": stats,
                "modelo_ml": {
                    "tempo_treinado": self.preditor.modelo_treinado,
                    "amostras": stats['total_impressoes']
                },
                "recomendacoes": {
                    "engrenagem": self.recomendador.recomendar("engrenagem"),
                    "texto": self.recomendador.recomendar("texto"),
                    "relevo": self.recomendador.recomendar("relevo")
                }
            }

        except Exception as e:
            print(f"Erro na análise: {e}")
            return {}
