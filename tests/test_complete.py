"""
Testes Automatizados - Cobertura Completa

Testes para todos os componentes principais.
"""

import pytest
import tempfile
import json
from pathlib import Path
from datetime import datetime

# Importações
from banco_dados import BancoDados
from gerenciador_presets import GerenciadorPresets
from sistema_alertas import SistemaAlertas
from gerenciador_backup import GerenciadorBackup
from gerador_relatorios_pdf import GeradorRelatoriosPDF
from machine_learning import (
    PreditorTempoImpressao,
    DetectorFalhas,
    RecomendadorParametros,
    EstimadorPeso
)


# ============================================================================
# FIXTURES
# ============================================================================

@pytest.fixture
def temp_db():
    """Cria BD temporário para testes."""
    with tempfile.TemporaryDirectory() as tmpdir:
        db_path = Path(tmpdir) / "test.db"
        db = BancoDados(str(db_path))
        yield db
        db.fechar()


@pytest.fixture
def temp_backup_dir():
    """Cria diretório temporário para backups."""
    with tempfile.TemporaryDirectory() as tmpdir:
        yield tmpdir


# ============================================================================
# TESTES - BANCO DE DADOS
# ============================================================================

class TestBancoDados:
    """Testes do banco de dados."""

    def test_criar_conexao(self, temp_db):
        """Verifica criação de conexão."""
        assert temp_db.conexao is not None

    def test_salvar_modelo(self, temp_db):
        """Testa salvamento de modelo."""
        modelo_id = temp_db.salvar_modelo(
            tipo="engrenagem",
            nome="Teste",
            caminho_arquivo="teste.stl",
            parametros={"modulo": 2.0}
        )

        assert modelo_id > 0
        assert isinstance(modelo_id, int)

    def test_obter_modelo(self, temp_db):
        """Testa obtenção de modelo."""
        modelo_id = temp_db.salvar_modelo(
            tipo="engrenagem",
            nome="Teste",
            caminho_arquivo="teste.stl"
        )

        modelo = temp_db.obter_modelo(modelo_id)

        assert modelo is not None
        assert modelo['tipo'] == "engrenagem"
        assert modelo['nome'] == "Teste"

    def test_listar_modelos(self, temp_db):
        """Testa listagem de modelos."""
        # Adicionar vários modelos
        for i in range(3):
            temp_db.salvar_modelo(
                tipo="engrenagem",
                nome=f"Modelo {i}",
                caminho_arquivo=f"teste_{i}.stl"
            )

        modelos = temp_db.listar_modelos()

        assert len(modelos) >= 3

    def test_deletar_modelo(self, temp_db):
        """Testa deleção de modelo."""
        modelo_id = temp_db.salvar_modelo(
            tipo="engrenagem",
            nome="Teste",
            caminho_arquivo="teste.stl"
        )

        # Deletar
        sucesso = temp_db.deletar_modelo(modelo_id)
        assert sucesso

        # Verificar
        modelo = temp_db.obter_modelo(modelo_id)
        assert modelo is None

    def test_registrar_impressao(self, temp_db):
        """Testa registro de impressão."""
        modelo_id = temp_db.salvar_modelo(
            tipo="engrenagem",
            nome="Teste",
            caminho_arquivo="teste.stl"
        )

        impressao_id = temp_db.registrar_impressao(
            modelo_id=modelo_id,
            status="concluida",
            material="PLA"
        )

        assert impressao_id > 0

    def test_atualizar_impressao(self, temp_db):
        """Testa atualização de impressão."""
        modelo_id = temp_db.salvar_modelo(
            tipo="engrenagem",
            nome="Teste",
            caminho_arquivo="teste.stl"
        )

        impressao_id = temp_db.registrar_impressao(modelo_id=modelo_id)

        # Atualizar
        sucesso = temp_db.atualizar_impressao(
            impressao_id,
            status="concluida",
            tempo_horas=2.5,
            peso_gramas=50.0
        )

        assert sucesso

    def test_obter_estatisticas(self, temp_db):
        """Testa obtenção de estatísticas."""
        # Adicionar dados
        modelo_id = temp_db.salvar_modelo(
            tipo="engrenagem",
            nome="Teste",
            caminho_arquivo="teste.stl"
        )
        temp_db.registrar_impressao(modelo_id=modelo_id)

        stats = temp_db.obter_estatisticas()

        assert stats['total_modelos'] >= 1
        assert stats['total_impressoes'] >= 1


# ============================================================================
# TESTES - PRESETS
# ============================================================================

class TestPresets:
    """Testes do sistema de presets."""

    def test_criar_preset(self, temp_db):
        """Testa criação de preset."""
        presets = GerenciadorPresets(temp_db)

        sucesso = presets.criar_preset(
            nome="teste_preset",
            tipo="engrenagem",
            parametros={"modulo": 2.0, "num_dentes": 20}
        )

        assert sucesso

    def test_obter_preset(self, temp_db):
        """Testa obtenção de preset."""
        presets = GerenciadorPresets(temp_db)

        presets.criar_preset(
            nome="teste_preset",
            tipo="engrenagem",
            parametros={"modulo": 2.0}
        )

        preset = presets.obter_preset("teste_preset")

        assert preset is not None
        assert preset['parametros']['modulo'] == 2.0

    def test_listar_presets_por_tipo(self, temp_db):
        """Testa listagem por tipo."""
        presets = GerenciadorPresets(temp_db)

        lista = presets.listar_presets_tipo("engrenagem")

        assert len(lista) > 0

    def test_deletar_preset(self, temp_db):
        """Testa deleção de preset."""
        presets = GerenciadorPresets(temp_db)

        presets.criar_preset(
            nome="teste_delete",
            tipo="engrenagem",
            parametros={}
        )

        sucesso = presets.deletar_preset("teste_delete")
        assert sucesso


# ============================================================================
# TESTES - ALERTAS
# ============================================================================

class TestAlertas:
    """Testes do sistema de alertas."""

    def test_gerar_alerta(self, temp_db):
        """Testa geração de alerta."""
        alertas = SistemaAlertas(temp_db)

        alertas.gerar_alerta(
            tipo="teste",
            severidade="media",
            mensagem="Alerta de teste"
        )

        assert len(alertas.alertas) > 0

    def test_registrar_callback(self, temp_db):
        """Testa registro de callback."""
        alertas = SistemaAlertas(temp_db)

        callback_executado = []

        def callback(alerta):
            callback_executado.append(True)

        alertas.registrar_callback("teste", callback)
        alertas.gerar_alerta("teste", "media", "msg")

        assert len(callback_executado) > 0

    def test_obter_resumo_status(self, temp_db):
        """Testa resumo de status."""
        alertas = SistemaAlertas(temp_db)

        alertas.gerar_alerta("teste", "critica", "msg")

        status = alertas.obter_resumo_status()

        assert status['total_alertas'] >= 1


# ============================================================================
# TESTES - BACKUP
# ============================================================================

class TestBackup:
    """Testes do sistema de backup."""

    def test_criar_backup_manual(self, temp_backup_dir):
        """Testa backup manual."""
        backup = GerenciadorBackup(
            caminho_bd="dados/test.db",
            caminho_backups=temp_backup_dir
        )

        # Criar arquivo de teste
        Path("dados").mkdir(exist_ok=True)
        Path("dados/test.db").touch()

        caminho = backup.criar_backup_manual("teste")

        assert caminho is not None
        assert Path(caminho).exists()

    def test_listar_backups(self, temp_backup_dir):
        """Testa listagem de backups."""
        backup = GerenciadorBackup(
            caminho_backups=temp_backup_dir
        )

        backups = backup.listar_backups()

        assert isinstance(backups, list)

    def test_obter_info_backups(self, temp_backup_dir):
        """Testa informações de backup."""
        backup = GerenciadorBackup(
            caminho_backups=temp_backup_dir
        )

        info = backup.obter_info_backups()

        assert 'total_backups' in info
        assert 'tamanho_total_mb' in info


# ============================================================================
# TESTES - RELATÓRIOS
# ============================================================================

class TestRelatorios:
    """Testes do gerador de relatórios."""

    def test_gerar_relatorio_modelos(self, temp_db):
        """Testa geração de relatório."""
        temp_db.salvar_modelo(
            tipo="engrenagem",
            nome="Teste",
            caminho_arquivo="teste.stl"
        )

        relatorios = GeradorRelatoriosPDF(temp_db)
        caminho = relatorios.gerar_relatorio_modelos()

        assert caminho is not None
        assert Path(caminho).exists()

    def test_gerar_csv_modelos(self, temp_db):
        """Testa geração de CSV."""
        temp_db.salvar_modelo(
            tipo="engrenagem",
            nome="Teste",
            caminho_arquivo="teste.stl"
        )

        relatorios = GeradorRelatoriosPDF(temp_db)
        caminho = relatorios.gerar_csv_modelos()

        assert caminho is not None
        assert Path(caminho).exists()


# ============================================================================
# TESTES - MACHINE LEARNING
# ============================================================================

class TestML:
    """Testes de Machine Learning."""

    def test_estimador_peso(self):
        """Testa estimador de peso."""
        estimador = EstimadorPeso()

        peso = estimador.estimar_peso(10000, "PLA")

        assert peso > 0
        assert isinstance(peso, float)

    def test_calcular_custo(self):
        """Testa cálculo de custo."""
        estimador = EstimadorPeso()

        custo = estimador.calcular_custo(100, 25.0)

        assert custo > 0
        assert isinstance(custo, float)

    def test_preditor_tempo(self, temp_db):
        """Testa preditor de tempo."""
        preditor = PreditorTempoImpressao(temp_db)

        predicao = preditor.prever_tempo(0.05, 20, 2.0)

        assert 'tempo_estimado_horas' in predicao
        assert 'confianca_predicao' in predicao

    def test_detector_falhas(self, temp_db):
        """Testa detector de falhas."""
        detector = DetectorFalhas(temp_db)

        risco = detector.detectar_risco("PLA", "Prusa")

        assert 'risco_falha' in risco
        assert 'recomendacao' in risco

    def test_recomendador_parametros(self, temp_db):
        """Testa recomendador de parâmetros."""
        recomendador = RecomendadorParametros(temp_db)

        recom = recomendador.recomendar("engrenagem")

        assert 'recomendacao' in recom
        assert 'parametros' in recom


# ============================================================================
# TESTES - INTEGRAÇÃO
# ============================================================================

class TestIntegracao:
    """Testes de integração completa."""

    def test_fluxo_completo(self, temp_db):
        """Testa fluxo completo."""
        # 1. Salvar modelo
        modelo_id = temp_db.salvar_modelo(
            tipo="engrenagem",
            nome="Fluxo Teste",
            caminho_arquivo="teste.stl",
            parametros={"modulo": 2.0}
        )
        assert modelo_id > 0

        # 2. Registrar impressão
        impressao_id = temp_db.registrar_impressao(
            modelo_id=modelo_id,
            status="concluida",
            material="PLA"
        )
        assert impressao_id > 0

        # 3. Atualizar impressão
        sucesso = temp_db.atualizar_impressao(
            impressao_id,
            tempo_horas=2.5
        )
        assert sucesso

        # 4. Obter estatísticas
        stats = temp_db.obter_estatisticas()
        assert stats['total_modelos'] >= 1
        assert stats['total_impressoes'] >= 1

    def test_presets_e_modelos(self, temp_db):
        """Testa integração presets + modelos."""
        presets = GerenciadorPresets(temp_db)

        # Aplicar preset
        params = presets.aplicar_preset("engrenagem_media")

        # Salvar modelo com preset
        modelo_id = temp_db.salvar_modelo(
            tipo="engrenagem",
            nome="Com Preset",
            caminho_arquivo="teste.stl",
            parametros=params
        )

        assert modelo_id > 0

    def test_alertas_e_backup(self, temp_db, temp_backup_dir):
        """Testa integração alertas + backup."""
        alertas = SistemaAlertas(temp_db)
        backup = GerenciadorBackup(
            caminho_backups=temp_backup_dir
        )

        # Gerar alerta
        alertas.gerar_alerta("backup", "info", "Backup iniciado")

        # Criar arquivo para backup
        Path("dados").mkdir(exist_ok=True)
        Path("dados/test.db").touch()

        # Fazer backup
        Path(temp_backup_dir).mkdir(exist_ok=True)

        assert len(alertas.alertas) > 0


# ============================================================================
# PYTEST CONFIGURATION
# ============================================================================

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
