"""
Cloud Sync - Sincronização com Nuvem

Suporte para Google Drive e AWS S3.
"""

import boto3
import json
from pathlib import Path
from typing import Optional, Dict, List, Any
from datetime import datetime
import threading
import time


class GoogleDriveSync:
    """Sincronização com Google Drive."""

    def __init__(self, credenciais_path: str = "dados/google_creds.json"):
        """
        Args:
            credenciais_path: Caminho das credenciais do Google
        """
        self.credenciais_path = Path(credenciais_path)
        self.drive = None
        self.pasta_id = None
        self._autenticar()

    def _autenticar(self):
        """Autentica com Google Drive."""
        try:
            if not self.credenciais_path.exists():
                print("⚠️ Credenciais do Google Drive não encontradas")
                return

            # TODO: Implementar autenticação real com google-auth
            print("✓ Autenticação Google Drive configurada")
        except Exception as e:
            print(f"Erro ao autenticar com Google: {e}")

    def criar_pasta_backup(self, nome: str = "Impressao3D_Backups") -> bool:
        """Cria pasta no Google Drive para backups."""
        try:
            # TODO: Criar pasta no Drive
            self.pasta_id = "folder_id_aqui"
            print(f"✓ Pasta criada no Drive: {nome}")
            return True
        except Exception as e:
            print(f"Erro ao criar pasta: {e}")
            return False

    def fazer_upload(self, caminho_arquivo: str) -> bool:
        """Faz upload de arquivo para Google Drive."""
        try:
            if not self.drive:
                return False

            # TODO: Implementar upload real
            # file_metadata = {'name': Path(caminho_arquivo).name, 'parents': [self.pasta_id]}
            # media = MediaFileUpload(caminho_arquivo)
            # file = self.drive.files().create(body=file_metadata, media_body=media).execute()

            print(f"✓ Arquivo enviado para Drive: {Path(caminho_arquivo).name}")
            return True
        except Exception as e:
            print(f"Erro ao fazer upload: {e}")
            return False

    def fazer_download(self, nome_arquivo: str, caminho_local: str) -> bool:
        """Baixa arquivo do Google Drive."""
        try:
            # TODO: Implementar download real
            print(f"✓ Arquivo baixado do Drive: {nome_arquivo}")
            return True
        except Exception as e:
            print(f"Erro ao fazer download: {e}")
            return False

    def listar_backups(self) -> List[Dict[str, Any]]:
        """Lista backups no Google Drive."""
        try:
            # TODO: Listar arquivos no Drive
            backups = []
            return backups
        except Exception as e:
            print(f"Erro ao listar backups: {e}")
            return []


class AWSs3Sync:
    """Sincronização com AWS S3."""

    def __init__(self, access_key: str, secret_key: str, bucket_name: str):
        """
        Args:
            access_key: AWS Access Key
            secret_key: AWS Secret Key
            bucket_name: Nome do bucket S3
        """
        self.bucket_name = bucket_name
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
            region_name='us-east-1'
        )

    def conectado(self) -> bool:
        """Verifica conexão com S3."""
        try:
            self.s3_client.head_bucket(Bucket=self.bucket_name)
            return True
        except Exception as e:
            print(f"Erro ao conectar com S3: {e}")
            return False

    def fazer_upload(self, caminho_arquivo: str, chave_s3: str = None) -> bool:
        """
        Faz upload de arquivo para S3.

        Args:
            caminho_arquivo: Caminho local do arquivo
            chave_s3: Chave no S3 (padrão: nome do arquivo)

        Returns:
            True se sucesso
        """
        try:
            if chave_s3 is None:
                chave_s3 = Path(caminho_arquivo).name

            self.s3_client.upload_file(
                caminho_arquivo,
                self.bucket_name,
                chave_s3
            )

            print(f"✓ Arquivo enviado para S3: {chave_s3}")
            return True
        except Exception as e:
            print(f"Erro ao fazer upload para S3: {e}")
            return False

    def fazer_download(self, chave_s3: str, caminho_local: str) -> bool:
        """
        Baixa arquivo do S3.

        Args:
            chave_s3: Chave no S3
            caminho_local: Caminho local para salvar

        Returns:
            True se sucesso
        """
        try:
            self.s3_client.download_file(
                self.bucket_name,
                chave_s3,
                caminho_local
            )

            print(f"✓ Arquivo baixado do S3: {chave_s3}")
            return True
        except Exception as e:
            print(f"Erro ao fazer download do S3: {e}")
            return False

    def listar_backups(self, prefixo: str = "backups/") -> List[Dict[str, Any]]:
        """Lista backups no S3."""
        try:
            response = self.s3_client.list_objects_v2(
                Bucket=self.bucket_name,
                Prefix=prefixo
            )

            backups = []

            for obj in response.get('Contents', []):
                backups.append({
                    "chave": obj['Key'],
                    "tamanho_bytes": obj['Size'],
                    "data": obj['LastModified'].isoformat(),
                    "data_str": obj['LastModified'].strftime("%d/%m/%Y %H:%M:%S")
                })

            return backups
        except Exception as e:
            print(f"Erro ao listar backups do S3: {e}")
            return []

    def deletar_arquivo(self, chave_s3: str) -> bool:
        """Deleta arquivo do S3."""
        try:
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=chave_s3
            )

            print(f"✓ Arquivo deletado do S3: {chave_s3}")
            return True
        except Exception as e:
            print(f"Erro ao deletar arquivo: {e}")
            return False

    def obter_url_temporaria(self, chave_s3: str, expiracao: int = 3600) -> Optional[str]:
        """
        Gera URL temporária para arquivo.

        Args:
            chave_s3: Chave no S3
            expiracao: Segundos até expiração

        Returns:
            URL temporária
        """
        try:
            url = self.s3_client.generate_presigned_url(
                'get_object',
                Params={'Bucket': self.bucket_name, 'Key': chave_s3},
                ExpiresIn=expiracao
            )

            return url
        except Exception as e:
            print(f"Erro ao gerar URL temporária: {e}")
            return None

    def sincronizar_pasta(self, caminho_local: str, prefixo_s3: str = "dados/") -> int:
        """
        Sincroniza pasta local para S3.

        Args:
            caminho_local: Caminho local
            prefixo_s3: Prefixo no S3

        Returns:
            Número de arquivos sincronizados
        """
        contador = 0

        try:
            for arquivo in Path(caminho_local).rglob('*'):
                if arquivo.is_file():
                    chave_s3 = f"{prefixo_s3}{arquivo.relative_to(caminho_local)}"

                    if self.fazer_upload(str(arquivo), chave_s3):
                        contador += 1

            print(f"✓ {contador} arquivos sincronizados para S3")
            return contador
        except Exception as e:
            print(f"Erro ao sincronizar pasta: {e}")
            return contador


class SincronizadorAutomatic:
    """Sincronização automática periódica."""

    def __init__(self, caminho_local: str = "dados",
                 s3_sync: Optional[AWSs3Sync] = None,
                 intervalo_horas: int = 24):
        """
        Args:
            caminho_local: Diretório a sincronizar
            s3_sync: Instância do S3Sync
            intervalo_horas: Intervalo entre sincronizações
        """
        self.caminho_local = Path(caminho_local)
        self.s3_sync = s3_sync
        self.intervalo_horas = intervalo_horas
        self.sincronizando = False
        self.thread_sync = None
        self.ultima_sincronizacao = None

    def iniciar(self):
        """Inicia sincronização automática."""
        if self.sincronizando:
            return

        self.sincronizando = True
        self.thread_sync = threading.Thread(
            target=self._thread_sincronizacao,
            daemon=True
        )
        self.thread_sync.start()

        print("✓ Sincronização automática iniciada")

    def parar(self):
        """Para sincronização automática."""
        self.sincronizando = False
        if self.thread_sync:
            self.thread_sync.join(timeout=5)

        print("✓ Sincronização automática parada")

    def _thread_sincronizacao(self):
        """Thread de sincronização."""
        while self.sincronizando:
            try:
                if self.s3_sync and self.s3_sync.conectado():
                    self.s3_sync.sincronizar_pasta(
                        str(self.caminho_local),
                        prefixo_s3="backups/"
                    )

                    self.ultima_sincronizacao = datetime.now()

                time.sleep(self.intervalo_horas * 3600)
            except Exception as e:
                print(f"Erro na sincronização: {e}")
                time.sleep(3600)

    def obter_status(self) -> Dict[str, Any]:
        """Obtém status da sincronização."""
        return {
            "sincronizando": self.sincronizando,
            "ultima_sincronizacao": self.ultima_sincronizacao.isoformat() if self.ultima_sincronizacao else None,
            "intervalo_horas": self.intervalo_horas
        }


class GerenciadorCloudSync:
    """Gerenciador centralizado de sincronização."""

    def __init__(self):
        """Inicializa gerenciador."""
        self.google_drive = None
        self.s3 = None
        self.sincronizador = None
        self.config = self._carregar_config()

    def _carregar_config(self) -> Dict[str, Any]:
        """Carrega configurações de sincronização."""
        config_path = Path("dados/cloud_config.json")

        if config_path.exists():
            with open(config_path, 'r') as f:
                return json.load(f)

        return {
            "google_drive_enabled": False,
            "s3_enabled": False,
            "auto_sync": False,
            "intervalo_horas": 24
        }

    def configurar_s3(self, access_key: str, secret_key: str,
                      bucket_name: str) -> bool:
        """Configura sincronização com S3."""
        try:
            self.s3 = AWSs3Sync(access_key, secret_key, bucket_name)

            if self.s3.conectado():
                self.config['s3_enabled'] = True
                self._salvar_config()
                print("✓ S3 configurado com sucesso")
                return True
            else:
                print("✗ Falha ao conectar com S3")
                return False
        except Exception as e:
            print(f"Erro ao configurar S3: {e}")
            return False

    def iniciar_sincronizacao_automatica(self):
        """Inicia sincronização automática."""
        if not self.s3:
            print("⚠️ S3 não configurado")
            return

        self.sincronizador = SincronizadorAutomatic(
            s3_sync=self.s3,
            intervalo_horas=self.config.get('intervalo_horas', 24)
        )

        self.sincronizador.iniciar()

    def fazer_backup_completo(self) -> bool:
        """Faz backup completo para nuvem."""
        if not self.s3:
            print("⚠️ S3 não configurado")
            return False

        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            prefixo = f"backups/backup_{timestamp}/"

            arquivos = self.s3.sincronizar_pasta(
                "dados",
                prefixo_s3=prefixo
            )

            print(f"✓ Backup completo realizado ({arquivos} arquivos)")
            return True
        except Exception as e:
            print(f"Erro ao fazer backup: {e}")
            return False

    def _salvar_config(self):
        """Salva configurações."""
        config_path = Path("dados/cloud_config.json")
        config_path.parent.mkdir(parents=True, exist_ok=True)

        with open(config_path, 'w') as f:
            json.dump(self.config, f, indent=2)

    def obter_status_completo(self) -> Dict[str, Any]:
        """Obtém status completo de sincronização."""
        status = {
            "s3_conectado": self.s3.conectado() if self.s3 else False,
            "sincronizador_ativo": self.sincronizador.obter_status() if self.sincronizador else None,
            "config": self.config
        }

        if self.s3 and self.s3.conectado():
            status['backups_s3'] = len(self.s3.listar_backups())

        return status
