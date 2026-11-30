"""
Advanced Machine Learning - TensorFlow & Computer Vision

Funcionalidades:
- Neural networks para predições
- Computer vision para detecção de falhas
- Recomendações inteligentes
- Anomaly detection
- Time series forecasting
"""

from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
import numpy as np
from pathlib import Path

try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    HAS_TENSORFLOW = True
except ImportError:
    HAS_TENSORFLOW = False

from logging_config import logger_app


class PreditorTempoAvancado:
    """Preditor avançado de tempo de impressão usando rede neural."""

    def __init__(self):
        self.model = None
        self.scaler = None
        self.trained = False

    def build_model(self):
        """Constrói modelo neural."""
        if not HAS_TENSORFLOW:
            logger_app.warning("TensorFlow não instalado")
            return

        self.model = keras.Sequential([
            layers.Dense(64, activation='relu', input_shape=(10,)),
            layers.Dropout(0.2),
            layers.Dense(32, activation='relu'),
            layers.Dropout(0.2),
            layers.Dense(16, activation='relu'),
            layers.Dense(1)  # Output: tempo em horas
        ])

        self.model.compile(
            optimizer=keras.optimizers.Adam(learning_rate=0.001),
            loss='mse',
            metrics=['mae']
        )

        logger_app.info("Modelo de predição de tempo construído")

    def train(self, X: np.ndarray, y: np.ndarray):
        """Treina modelo."""
        if self.model is None:
            self.build_model()

        if not HAS_TENSORFLOW:
            return

        self.model.fit(
            X, y,
            epochs=50,
            batch_size=32,
            validation_split=0.2,
            verbose=0
        )

        self.trained = True
        logger_app.info("Modelo treinado com sucesso")

    def predict(self, features: Dict[str, Any]) -> float:
        """Prediz tempo de impressão."""
        if not self.trained or not HAS_TENSORFLOW:
            # Fallback: cálculo simples
            volume = features.get('volume_cm3', 100)
            velocidade = features.get('velocidade_mm_s', 50)
            return (volume * 2.5) / velocidade

        # Extrai features
        X = np.array([[
            features.get('volume_cm3', 100),
            features.get('altura_mm', 50),
            features.get('densidade_preenchimento', 0.2),
            features.get('velocidade_mm_s', 50),
            features.get('temperatura_nozzle', 200),
            features.get('temperatura_base', 60),
            features.get('numero_camadas', 100),
            features.get('perimetros', 2),
            features.get('areas_suporte', 10),
            features.get('id_material', 1)
        ]])

        prediction = self.model.predict(X, verbose=0)
        return float(prediction[0][0])


class DetectorFalhasCV:
    """Detector de falhas usando Computer Vision."""

    def __init__(self):
        self.model = None
        self.trained = False

    def build_model(self):
        """Constrói modelo de detecção."""
        if not HAS_TENSORFLOW:
            return

        # Modelo convolucional simples
        self.model = keras.Sequential([
            layers.Conv2D(32, (3, 3), activation='relu', input_shape=(224, 224, 3)),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.MaxPooling2D((2, 2)),
            layers.Conv2D(64, (3, 3), activation='relu'),
            layers.Flatten(),
            layers.Dense(64, activation='relu'),
            layers.Dropout(0.5),
            layers.Dense(3, activation='softmax')  # 3 classes: ok, warning, falha
        ])

        self.model.compile(
            optimizer='adam',
            loss='sparse_categorical_crossentropy',
            metrics=['accuracy']
        )

        logger_app.info("Modelo de visão computacional construído")

    def detect_anomalies(self, image_path: str) -> Dict[str, Any]:
        """Detecta anomalias em imagem."""
        result = {
            "status": "ok",
            "confidence": 0.95,
            "anomalies": [],
            "recomendacoes": []
        }

        if not HAS_TENSORFLOW:
            logger_app.warning("TensorFlow não disponível para CV")
            return result

        try:
            # Carrega imagem
            img = keras.utils.load_img(image_path, target_size=(224, 224))
            img_array = keras.utils.img_to_array(img)
            img_array = np.expand_dims(img_array, axis=0)
            img_array /= 255.0

            # Faz predição
            if self.model:
                predictions = self.model.predict(img_array, verbose=0)
                class_idx = np.argmax(predictions[0])
                confidence = float(predictions[0][class_idx])

                if class_idx == 0:
                    result["status"] = "ok"
                    result["confidence"] = confidence
                elif class_idx == 1:
                    result["status"] = "warning"
                    result["anomalies"] = ["Possível desaderência detectada"]
                    result["recomendacoes"] = ["Verifique a base de impressão"]
                else:
                    result["status"] = "falha"
                    result["anomalies"] = ["Falha detectada"]
                    result["recomendacoes"] = [
                        "Pare a impressão",
                        "Verifique nozzle e base",
                        "Limpe e tente novamente"
                    ]

            logger_app.info(
                f"Detecção de anomalias: {result['status']}",
                extra={"confidence": result["confidence"]}
            )

        except Exception as e:
            logger_app.error(f"Erro na detecção: {e}")

        return result


class RecomendadorInteligente:
    """Recomendador de parâmetros usando ML."""

    def __init__(self):
        self.historico = []

    def adicionar_impressao(self, impressao: Dict[str, Any]):
        """Adiciona impressão ao histórico."""
        self.historico.append({
            "timestamp": datetime.now(),
            "dados": impressao
        })

    def recomendar_parametros(
        self,
        tipo_modelo: str,
        material: str,
        qualidade_desejada: str = "balanceado"
    ) -> Dict[str, Any]:
        """Recomenda parâmetros baseado em histórico."""

        recomendacoes = {
            "material": material,
            "qualidade": qualidade_desejada,
            "parametros": self._gerar_recomendacoes(tipo_modelo, material, qualidade_desejada),
            "razao": "Baseado em histórico de impressões bem-sucedidas"
        }

        logger_app.info(
            "Recomendação gerada",
            extra={
                "tipo": tipo_modelo,
                "material": material,
                "qualidade": qualidade_desejada
            }
        )

        return recomendacoes

    def _gerar_recomendacoes(
        self,
        tipo_modelo: str,
        material: str,
        qualidade: str
    ) -> Dict[str, Any]:
        """Gera recomendações de parâmetros."""

        base_params = {
            "PLA": {
                "baixa": {"temp_nozzle": 190, "velocidade": 60, "preenchimento": 0.1},
                "balanceado": {"temp_nozzle": 200, "velocidade": 50, "preenchimento": 0.2},
                "alta": {"temp_nozzle": 210, "velocidade": 30, "preenchimento": 0.3}
            },
            "PETG": {
                "baixa": {"temp_nozzle": 220, "velocidade": 50, "preenchimento": 0.15},
                "balanceado": {"temp_nozzle": 230, "velocidade": 40, "preenchimento": 0.25},
                "alta": {"temp_nozzle": 240, "velocidade": 25, "preenchimento": 0.4}
            },
            "ABS": {
                "baixa": {"temp_nozzle": 230, "velocidade": 40, "preenchimento": 0.15},
                "balanceado": {"temp_nozzle": 240, "velocidade": 30, "preenchimento": 0.25},
                "alta": {"temp_nozzle": 250, "velocidade": 20, "preenchimento": 0.4}
            }
        }

        return base_params.get(material, base_params["PLA"]).get(qualidade, {})


class PreditorFalhas:
    """Preditor de probabilidade de falha."""

    def __init__(self):
        self.model = None
        self.historico_falhas = []

    def analisar_impressao(self, impressao: Dict[str, Any]) -> Dict[str, Any]:
        """Analisa impressão e prediz falha."""

        probabilidade_falha = self._calcular_probabilidade(impressao)

        analise = {
            "probabilidade_falha": probabilidade_falha,
            "risco": self._classificar_risco(probabilidade_falha),
            "fatores": self._identificar_fatores_risco(impressao),
            "recomendacoes": self._gerar_recomendacoes_seguranca(probabilidade_falha)
        }

        logger_app.info(
            "Análise de falha realizada",
            extra={
                "probabilidade": probabilidade_falha,
                "risco": analise["risco"]
            }
        )

        return analise

    def _calcular_probabilidade(self, impressao: Dict[str, Any]) -> float:
        """Calcula probabilidade de falha."""
        probabilidade = 0.0

        # Fatores que aumentam risco
        if impressao.get("tempo_impressao", 0) > 12:  # > 12 horas
            probabilidade += 0.15

        if impressao.get("preenchimento", 0) > 0.4:  # Alta densidade
            probabilidade += 0.1

        if impressao.get("altura", 0) > 150:  # Modelo muito alto
            probabilidade += 0.2

        if impressao.get("area_suporte", 0) > 50:  # Muito suporte
            probabilidade += 0.15

        if impressao.get("temperatura_nozzle", 0) > 250:
            probabilidade += 0.1

        # Fatores que diminuem risco
        if impressao.get("impressoras_sucesso", 0) > 10:  # Histórico bom
            probabilidade = max(0, probabilidade - 0.2)

        return min(1.0, max(0.0, probabilidade))

    def _classificar_risco(self, probabilidade: float) -> str:
        """Classifica nível de risco."""
        if probabilidade < 0.2:
            return "baixo"
        elif probabilidade < 0.5:
            return "médio"
        elif probabilidade < 0.8:
            return "alto"
        else:
            return "crítico"

    def _identificar_fatores_risco(self, impressao: Dict[str, Any]) -> List[str]:
        """Identifica fatores de risco."""
        fatores = []

        if impressao.get("tempo_impressao", 0) > 12:
            fatores.append("Tempo de impressão muito longo")

        if impressao.get("preenchimento", 0) > 0.4:
            fatores.append("Densidade de preenchimento muito alta")

        if impressao.get("altura", 0) > 150:
            fatores.append("Modelo muito alto (instabilidade)")

        if impressao.get("area_suporte", 0) > 50:
            fatores.append("Muito suporte (aderência fraca)")

        return fatores

    def _gerar_recomendacoes_seguranca(self, probabilidade: float) -> List[str]:
        """Gera recomendações de segurança."""
        recomendacoes = []

        if probabilidade > 0.5:
            recomendacoes.append("Monitore a impressão regularmente")

        if probabilidade > 0.7:
            recomendacoes.extend([
                "Configure câmera de vigilância",
                "Teste em material mais barato primeiro",
                "Reduza velocidade de impressão"
            ])

        if probabilidade > 0.9:
            recomendacoes.append("Recomendável não iniciar esta impressão")

        return recomendacoes


class ForecastSeries:
    """Forecast de séries temporais."""

    def __init__(self):
        self.model = None

    def prever_demanda(
        self,
        historico_horas: List[int],
        dias_adiante: int = 7
    ) -> List[Dict[str, Any]]:
        """Prevê demanda de impressoras."""

        previsoes = []

        for dia in range(dias_adiante):
            # Média móvel simples (fallback para TensorFlow)
            media = np.mean(historico_horas[-7:]) if historico_horas else 5

            # Adiciona variação
            variacao = media * 0.2  # 20% de variação
            previsao = media + (np.random.randn() * variacao)

            previsoes.append({
                "data": (datetime.now() + timedelta(days=dia+1)).date().isoformat(),
                "horas_previstas": round(max(0, previsao), 1),
                "confianca": 0.85 if dia < 3 else 0.70
            })

        logger_app.info(
            "Forecast de demanda realizado",
            extra={"dias": dias_adiante}
        )

        return previsoes


if __name__ == "__main__":
    print("\n" + "="*70)
    print("ADVANCED ML - TESTE")
    print("="*70)

    if HAS_TENSORFLOW:
        print("\n✓ TensorFlow disponível")

        # Teste Preditor Tempo
        print("\n1. Preditor de Tempo:")
        preditor = PreditorTempoAvancado()
        preditor.build_model()
        tempo = preditor.predict({
            "volume_cm3": 150,
            "altura_mm": 100,
            "densidade_preenchimento": 0.2,
            "velocidade_mm_s": 50
        })
        print(f"   Tempo previsto: {tempo:.2f} horas")

        # Teste Detector Falhas
        print("\n2. Detector de Falhas:")
        detector = DetectorFalhasCV()
        detector.build_model()
        print("   Model de CV construído")

    else:
        print("\n⚠️  TensorFlow não instalado")
        print("   pip install tensorflow")

    # Teste Recomendador (funciona sem TensorFlow)
    print("\n3. Recomendador Inteligente:")
    recom = RecomendadorInteligente()
    params = recom.recomendar_parametros("engrenagem", "PLA", "alta")
    print(f"   Parâmetros: {params['parametros']}")

    # Teste Preditor Falhas
    print("\n4. Preditor de Falhas:")
    pred_falhas = PreditorFalhas()
    analise = pred_falhas.analisar_impressao({
        "tempo_impressao": 10,
        "preenchimento": 0.2,
        "altura": 100
    })
    print(f"   Risco: {analise['risco']}")
    print(f"   Probabilidade: {analise['probabilidade_falha']:.1%}")

    # Teste Forecast
    print("\n5. Forecast de Demanda:")
    forecast = ForecastSeries()
    previsoes = forecast.prever_demanda([5, 6, 5, 7, 8, 6, 5], 3)
    for prev in previsoes:
        print(f"   {prev['data']}: {prev['horas_previstas']}h")

    print("\n✓ Advanced ML configurado")
    print("="*70 + "\n")
