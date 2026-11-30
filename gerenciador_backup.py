"""
Gerenciador de Backup - Backup automático e restauração do BD

Mantém backups periódicos do banco de dados e presets.
"""

import shutil
import sqlite3
import gzip
import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Any
import threading


class GerenciadorBackup:
    """Gerenciador de backups automáticos."""

    def __init__(self, caminho_bd: str = "dados/impressoes_3d.db",
                 caminho_backups: str = "dados/backups"):
        """
        Args:
            caminho_bd: Caminho do arquivo do BD
            caminho_backups: Diretório para armazenar backups
        """
        self.caminho_bd = Path(caminho_bd)
        self.caminho_backups = Path(caminho_backups)
        self.caminho_backups.mkdir(parents=True, exist_ok=True)

        self.backup_automatico_ativo = False
        self.thread_backup = None
        self.intervalo_horas = 24

    def criar_backup_manual(self, nome_customizado: str = None) -> Optional[str]:
        """
        Cria backup manual do BD.

        Args:
            nome_customizado: Nome customizado para o backup

        Returns:
            Caminho do arquivo de backup
        """
        try:
            if not self.caminho_bd.exists():
                print(f"BD não encontrado: {self.caminho_bd}")
                return None

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

            if nome_customizado:
                nome_arquivo = f"backup_{nome_customizado}_{timestamp}.db.gz"
            else:
                nome_arquivo = f"backup_{timestamp}.db.gz"

            caminho_backup = self.caminho_backups / nome_arquivo

            # Compactar BD
            with open(self.caminho_bd, 'rb') as f_in:
                with gzip.open(caminho_backup, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)

            tamanho_mb = caminho_backup.stat().st_size / 1024 / 1024
            print(f"✓ Backup criado: {nome_arquivo} ({tamanho_mb:.2f} MB)")

            return str(caminho_backup)

        except Exception as e:
            print(f"✗ Erro ao criar backup: {e}")
            return None

    def restaurar_backup(self, caminho_backup: str) -> bool:
        """
        Restaura BD a partir de um backup.

        Args:
            caminho_backup: Caminho do arquivo de backup (.db.gz)

        Returns:
            True se sucesso
        """
        try:
            caminho_backup = Path(caminho_backup)

            if not caminho_backup.exists():
                print(f"Arquivo de backup não encontrado: {caminho_backup}")
                return False

            # Criar backup do BD atual antes de restaurar
            backup_atual = self.caminho_backups / f"backup_pre_restauracao_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db.gz"

            with open(self.caminho_bd, 'rb') as f_in:
                with gzip.open(backup_atual, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)

            print(f"✓ Backup do BD atual criado: {backup_atual}")

            # Restaurar backup
            with gzip.open(caminho_backup, 'rb') as f_in:
                with open(self.caminho_bd, 'wb') as f_out:
                    shutil.copyfileobj(f_in, f_out)

            print(f"✓ BD restaurado a partir de: {caminho_backup}")
            return True

        except Exception as e:
            print(f"✗ Erro ao restaurar backup: {e}")
            return False

    def listar_backups(self, limite: int = 50) -> List[Dict[str, Any]]:
        """Lista backups disponíveis."""
        backups = []

        for arquivo in sorted(self.caminho_backups.glob("backup_*.db.gz"), reverse=True)[:limite]:
            stats = arquivo.stat()
            backups.append({
                "nome": arquivo.name,
                "caminho": str(arquivo),
                "tamanho_mb": stats.st_size / 1024 / 1024,
                "data": datetime.fromtimestamp(stats.st_mtime),
                "data_str": datetime.fromtimestamp(stats.st_mtime).strftime("%d/%m/%Y %H:%M:%S")
            })

        return backups

    def deletar_backup(self, nome_arquivo: str) -> bool:
        """Deleta um backup específico."""
        try:
            caminho = self.caminho_backups / nome_arquivo

            if caminho.exists():
                caminho.unlink()
                print(f"✓ Backup deletado: {nome_arquivo}")
                return True

            return False

        except Exception as e:
            print(f"✗ Erro ao deletar backup: {e}")
            return False

    def limpar_backups_antigos(self, dias: int = 30) -> int:
        """
        Remove backups mais antigos que N dias.

        Args:
            dias: Número de dias

        Returns:
            Número de backups removidos
        """
        limite = datetime.now() - timedelta(days=dias)
        removidos = 0

        for arquivo in self.caminho_backups.glob("backup_*.db.gz"):
            if datetime.fromtimestamp(arquivo.stat().st_mtime) < limite:
                try:
                    arquivo.unlink()
                    removidos += 1
                except Exception as e:
                    print(f"Erro ao remover {arquivo}: {e}")

        if removidos > 0:
            print(f"✓ {removidos} backup(s) antigo(s) removido(s)")

        return removidos

    def iniciar_backup_automatico(self, intervalo_horas: int = 24):
        """Inicia backup automático periódico."""
        if self.backup_automatico_ativo:
            return

        self.intervalo_horas = intervalo_horas
        self.backup_automatico_ativo = True
        self.thread_backup = threading.Thread(
            target=self._thread_backup_automatico,
            daemon=True
        )
        self.thread_backup.start()

        print(f"✓ Backup automático iniciado (intervalo: {intervalo_horas}h)")

    def parar_backup_automatico(self):
        """Para backup automático."""
        self.backup_automatico_ativo = False
        if self.thread_backup:
            self.thread_backup.join(timeout=5)

        print("✓ Backup automático parado")

    def _thread_backup_automatico(self):
        """Thread de backup automático."""
        import time

        while self.backup_automatico_ativo:
            try:
                self.criar_backup_manual()
                self.limpar_backups_antigos(dias=30)

                # Aguardar intervalo
                time.sleep(self.intervalo_horas * 3600)

            except Exception as e:
                print(f"Erro no backup automático: {e}")
                time.sleep(3600)  # Tentar novamente em 1 hora

    def exportar_metadados_backup(self, caminho_arquivo: str = None) -> str:
        """Exporta metadados de todos os backups."""
        if caminho_arquivo is None:
            caminho_arquivo = f"saidas/metadados_backups_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"

        backups = self.listar_backups(limite=999)

        dados = {
            "data_exportacao": datetime.now().isoformat(),
            "total_backups": len(backups),
            "tamanho_total_mb": sum(b["tamanho_mb"] for b in backups),
            "backups": [
                {
                    "nome": b["nome"],
                    "tamanho_mb": b["tamanho_mb"],
                    "data": b["data"].isoformat()
                }
                for b in backups
            ]
        }

        Path(caminho_arquivo).parent.mkdir(parents=True, exist_ok=True)

        with open(caminho_arquivo, 'w', encoding='utf-8') as f:
            json.dump(dados, f, indent=2, ensure_ascii=False)

        return caminho_arquivo

    def obter_info_backups(self) -> Dict[str, Any]:
        """Obtém informações gerais dos backups."""
        backups = self.listar_backups(limite=999)

        total_mb = sum(b["tamanho_mb"] for b in backups)

        if backups:
            backup_mais_recente = backups[0]["data"]
            backup_mais_antigo = backups[-1]["data"]
        else:
            backup_mais_recente = None
            backup_mais_antigo = None

        return {
            "total_backups": len(backups),
            "tamanho_total_mb": total_mb,
            "tamanho_medio_mb": total_mb / len(backups) if backups else 0,
            "backup_mais_recente": backup_mais_recente.isoformat() if backup_mais_recente else None,
            "backup_mais_antigo": backup_mais_antigo.isoformat() if backup_mais_antigo else None,
            "backup_automatico_ativo": self.backup_automatico_ativo,
            "intervalo_horas": self.intervalo_horas
        }

    def criar_backup_completo(self, incluir_presets: bool = True,
                             incluir_modelos: bool = True) -> Dict[str, str]:
        """
        Cria backup completo (BD + arquivos relacionados).

        Args:
            incluir_presets: Incluir presets
            incluir_modelos: Incluir modelos STL

        Returns:
            Dicionário com caminhos dos backups
        """
        resultado = {}

        # Backup do BD
        backup_bd = self.criar_backup_manual("completo")
        if backup_bd:
            resultado["bd"] = backup_bd

        # Backup de presets
        if incluir_presets:
            try:
                caminho_presets = Path("dados/presets.json")
                if caminho_presets.exists():
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    destino = self.caminho_backups / f"presets_backup_{timestamp}.json"
                    shutil.copy(caminho_presets, destino)
                    resultado["presets"] = str(destino)
            except Exception as e:
                print(f"Erro ao fazer backup de presets: {e}")

        # Backup de modelos (apenas referências)
        if incluir_modelos:
            try:
                caminho_saidas = Path("saidas")
                if caminho_saidas.exists():
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    arquivo_manifesto = self.caminho_backups / f"modelos_manifesto_{timestamp}.json"

                    modelos = []
                    for stl in caminho_saidas.glob("*.stl"):
                        modelos.append({
                            "nome": stl.name,
                            "tamanho_mb": stl.stat().st_size / 1024 / 1024
                        })

                    with open(arquivo_manifesto, 'w') as f:
                        json.dump(modelos, f, indent=2)

                    resultado["modelos_manifesto"] = str(arquivo_manifesto)
            except Exception as e:
                print(f"Erro ao fazer manifesto de modelos: {e}")

        return resultado

    def restaurar_backup_completo(self, caminho_backup_bd: str,
                                 caminho_backup_presets: str = None) -> bool:
        """Restaura backup completo."""
        try:
            # Restaurar BD
            if not self.restaurar_backup(caminho_backup_bd):
                return False

            # Restaurar presets
            if caminho_backup_presets and Path(caminho_backup_presets).exists():
                try:
                    shutil.copy(caminho_backup_presets, "dados/presets.json")
                    print("✓ Presets restaurados")
                except Exception as e:
                    print(f"Aviso ao restaurar presets: {e}")

            return True

        except Exception as e:
            print(f"✗ Erro ao restaurar backup completo: {e}")
            return False
