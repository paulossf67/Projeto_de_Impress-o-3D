"""
Banco de Dados SQLite - Histórico de modelos e impressões

Armazena histórico de tudo que foi gerado e impresso.
"""

import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Optional, Any


class BancoDados:
    """Gerenciador de banco de dados SQLite."""

    def __init__(self, caminho_db: str = "dados/impressoes_3d.db"):
        """
        Args:
            caminho_db: Caminho do arquivo SQLite
        """
        self.caminho = Path(caminho_db)
        self.caminho.parent.mkdir(parents=True, exist_ok=True)
        self.conexao = None
        self.inicializar()

    def inicializar(self):
        """Inicializa banco de dados e cria tabelas."""
        self.conexao = sqlite3.connect(str(self.caminho))
        self.conexao.row_factory = sqlite3.Row

        cursor = self.conexao.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS modelos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tipo TEXT NOT NULL,
                nome TEXT NOT NULL,
                descricao TEXT,
                caminho_arquivo TEXT,
                tamanho_mb REAL,
                data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP,
                parametros JSON,
                metadados JSON
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS impressoes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                modelo_id INTEGER NOT NULL,
                data_inicio DATETIME DEFAULT CURRENT_TIMESTAMP,
                data_fim DATETIME,
                status TEXT,
                tempo_horas REAL,
                peso_gramas REAL,
                material TEXT,
                impressora TEXT,
                notas TEXT,
                FOREIGN KEY (modelo_id) REFERENCES modelos(id)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS presets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                tipo TEXT NOT NULL,
                descricao TEXT,
                parametros JSON NOT NULL,
                data_criacao DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS configuracoes (
                chave TEXT PRIMARY KEY,
                valor TEXT,
                tipo TEXT,
                data_atualizacao DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        """)

        self.conexao.commit()

    def fechar(self):
        """Fecha conexão com banco de dados."""
        if self.conexao:
            self.conexao.close()

    def salvar_modelo(self, tipo: str, nome: str, caminho_arquivo: str,
                     parametros: Dict[str, Any] = None,
                     metadados: Dict[str, Any] = None,
                     descricao: str = None) -> int:
        """
        Salva informações de um modelo gerado.

        Args:
            tipo: Tipo do modelo (engrenagem, texto, relevo, etc)
            nome: Nome descritivo
            caminho_arquivo: Caminho do arquivo STL
            parametros: Dicionário com parâmetros usados
            metadados: Informações adicionais
            descricao: Descrição do modelo

        Returns:
            ID do modelo inserido
        """
        try:
            tamanho_mb = Path(caminho_arquivo).stat().st_size / 1024 / 1024
        except:
            tamanho_mb = 0

        cursor = self.conexao.cursor()

        cursor.execute("""
            INSERT INTO modelos
            (tipo, nome, descricao, caminho_arquivo, tamanho_mb, parametros, metadados)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            tipo,
            nome,
            descricao,
            caminho_arquivo,
            tamanho_mb,
            json.dumps(parametros or {}),
            json.dumps(metadados or {})
        ))

        self.conexao.commit()
        return cursor.lastrowid

    def obter_modelo(self, id_modelo: int) -> Optional[Dict]:
        """Obtém informações de um modelo."""
        cursor = self.conexao.cursor()

        cursor.execute("SELECT * FROM modelos WHERE id = ?", (id_modelo,))
        row = cursor.fetchone()

        if row:
            return dict(row)
        return None

    def listar_modelos(self, tipo: str = None, limite: int = 50) -> List[Dict]:
        """Lista modelos salvos."""
        cursor = self.conexao.cursor()

        if tipo:
            cursor.execute(
                "SELECT * FROM modelos WHERE tipo = ? ORDER BY data_criacao DESC LIMIT ?",
                (tipo, limite)
            )
        else:
            cursor.execute(
                "SELECT * FROM modelos ORDER BY data_criacao DESC LIMIT ?",
                (limite,)
            )

        return [dict(row) for row in cursor.fetchall()]

    def deletar_modelo(self, id_modelo: int) -> bool:
        """Deleta modelo do histórico."""
        cursor = self.conexao.cursor()

        cursor.execute("DELETE FROM modelos WHERE id = ?", (id_modelo,))
        self.conexao.commit()

        return cursor.rowcount > 0

    def registrar_impressao(self, modelo_id: int, status: str = "iniciada",
                          material: str = None, impressora: str = None,
                          notas: str = None) -> int:
        """
        Registra início de uma impressão.

        Args:
            modelo_id: ID do modelo a imprimir
            status: Status (iniciada, concluida, falhou, pausada)
            material: Material usado (PLA, PETG, etc)
            impressora: Nome da impressora
            notas: Notas adicionais

        Returns:
            ID do registro de impressão
        """
        cursor = self.conexao.cursor()

        cursor.execute("""
            INSERT INTO impressoes
            (modelo_id, status, material, impressora, notas)
            VALUES (?, ?, ?, ?, ?)
        """, (modelo_id, status, material, impressora, notas))

        self.conexao.commit()
        return cursor.lastrowid

    def atualizar_impressao(self, id_impressao: int, status: str = None,
                           tempo_horas: float = None, peso_gramas: float = None,
                           notas: str = None) -> bool:
        """Atualiza informações de uma impressão."""
        cursor = self.conexao.cursor()

        updates = []
        params = []

        if status:
            updates.append("status = ?")
            params.append(status)

        if tempo_horas is not None:
            updates.append("tempo_horas = ?")
            params.append(tempo_horas)

        if peso_gramas is not None:
            updates.append("peso_gramas = ?")
            params.append(peso_gramas)

        if notas:
            updates.append("notas = ?")
            params.append(notas)

        if status == "concluida":
            updates.append("data_fim = CURRENT_TIMESTAMP")

        if not updates:
            return False

        params.append(id_impressao)

        query = f"UPDATE impressoes SET {', '.join(updates)} WHERE id = ?"
        cursor.execute(query, params)
        self.conexao.commit()

        return cursor.rowcount > 0

    def obter_historico_impressoes(self, modelo_id: int = None,
                                   limite: int = 20) -> List[Dict]:
        """Obtém histórico de impressões."""
        cursor = self.conexao.cursor()

        if modelo_id:
            cursor.execute("""
                SELECT * FROM impressoes
                WHERE modelo_id = ?
                ORDER BY data_inicio DESC
                LIMIT ?
            """, (modelo_id, limite))
        else:
            cursor.execute("""
                SELECT * FROM impressoes
                ORDER BY data_inicio DESC
                LIMIT ?
            """, (limite,))

        return [dict(row) for row in cursor.fetchall()]

    def salvar_preset(self, nome: str, tipo: str, parametros: Dict[str, Any],
                     descricao: str = None) -> bool:
        """Salva um preset de configuração."""
        cursor = self.conexao.cursor()

        try:
            cursor.execute("""
                INSERT OR REPLACE INTO presets
                (nome, tipo, descricao, parametros)
                VALUES (?, ?, ?, ?)
            """, (nome, tipo, descricao, json.dumps(parametros)))

            self.conexao.commit()
            return True
        except:
            return False

    def obter_preset(self, nome: str) -> Optional[Dict]:
        """Obtém um preset."""
        cursor = self.conexao.cursor()

        cursor.execute("SELECT * FROM presets WHERE nome = ?", (nome,))
        row = cursor.fetchone()

        if row:
            d = dict(row)
            d['parametros'] = json.loads(d['parametros'])
            return d
        return None

    def listar_presets(self, tipo: str = None) -> List[Dict]:
        """Lista presets disponíveis."""
        cursor = self.conexao.cursor()

        if tipo:
            cursor.execute("SELECT * FROM presets WHERE tipo = ? ORDER BY nome", (tipo,))
        else:
            cursor.execute("SELECT * FROM presets ORDER BY nome")

        presets = []
        for row in cursor.fetchall():
            d = dict(row)
            d['parametros'] = json.loads(d['parametros'])
            presets.append(d)

        return presets

    def deletar_preset(self, nome: str) -> bool:
        """Deleta um preset."""
        cursor = self.conexao.cursor()

        cursor.execute("DELETE FROM presets WHERE nome = ?", (nome,))
        self.conexao.commit()

        return cursor.rowcount > 0

    def obter_configuracao(self, chave: str) -> Optional[Any]:
        """Obtém valor de configuração."""
        cursor = self.conexao.cursor()

        cursor.execute("SELECT valor, tipo FROM configuracoes WHERE chave = ?", (chave,))
        row = cursor.fetchone()

        if row:
            valor, tipo = row
            if tipo == "json":
                return json.loads(valor)
            elif tipo == "int":
                return int(valor)
            elif tipo == "float":
                return float(valor)
            elif tipo == "bool":
                return valor.lower() == "true"
            return valor

        return None

    def salvar_configuracao(self, chave: str, valor: Any) -> bool:
        """Salva valor de configuração."""
        cursor = self.conexao.cursor()

        if isinstance(valor, bool):
            tipo = "bool"
            valor_str = str(valor).lower()
        elif isinstance(valor, int):
            tipo = "int"
            valor_str = str(valor)
        elif isinstance(valor, float):
            tipo = "float"
            valor_str = str(valor)
        elif isinstance(valor, (dict, list)):
            tipo = "json"
            valor_str = json.dumps(valor)
        else:
            tipo = "text"
            valor_str = str(valor)

        cursor.execute("""
            INSERT OR REPLACE INTO configuracoes
            (chave, valor, tipo)
            VALUES (?, ?, ?)
        """, (chave, valor_str, tipo))

        self.conexao.commit()
        return True

    def obter_estatisticas(self) -> Dict[str, Any]:
        """Retorna estatísticas gerais."""
        cursor = self.conexao.cursor()

        cursor.execute("SELECT COUNT(*) as total FROM modelos")
        total_modelos = cursor.fetchone()['total']

        cursor.execute("SELECT COUNT(*) as total FROM impressoes")
        total_impressoes = cursor.fetchone()['total']

        cursor.execute("SELECT COUNT(*) as total FROM impressoes WHERE status = 'concluida'")
        impressoes_concluidas = cursor.fetchone()['total']

        cursor.execute("SELECT SUM(tamanho_mb) as total FROM modelos")
        tamanho_total = cursor.fetchone()['total'] or 0

        cursor.execute("SELECT COUNT(DISTINCT tipo) as total FROM modelos")
        tipos_modelos = cursor.fetchone()['total']

        cursor.execute("SELECT SUM(tempo_horas) as total FROM impressoes WHERE status = 'concluida'")
        tempo_total_horas = cursor.fetchone()['total'] or 0

        return {
            "total_modelos": total_modelos,
            "total_impressoes": total_impressoes,
            "impressoes_concluidas": impressoes_concluidas,
            "tamanho_total_mb": float(tamanho_total),
            "tipos_modelos": tipos_modelos,
            "tempo_impressao_total_horas": float(tempo_total_horas)
        }
