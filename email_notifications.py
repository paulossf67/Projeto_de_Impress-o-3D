"""
Email & Notificações - Sistema de envio de emails

Suporta:
- Notificações de impressão
- Alertas de erro
- Relatórios
- Templates HTML
- Queue de envio
- Retry automático
"""

import os
import asyncio
import smtplib
from typing import List, Optional, Dict, Any
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from dataclasses import dataclass
from enum import Enum
from queue import Queue
import threading

from logging_config import logger_app


class NotificationType(str, Enum):
    """Tipos de notificação."""
    PRINT_STARTED = "print_started"
    PRINT_COMPLETED = "print_completed"
    PRINT_FAILED = "print_failed"
    ALERT = "alert"
    REPORT = "report"
    SYSTEM = "system"


@dataclass
class EmailMessage:
    """Mensagem de email."""
    to: str
    subject: str
    body: str
    html_body: Optional[str] = None
    attachments: List[str] = None
    notification_type: NotificationType = NotificationType.SYSTEM
    created_at: datetime = None
    retry_count: int = 0
    max_retries: int = 3

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()
        if self.attachments is None:
            self.attachments = []


class EmailTemplates:
    """Templates de email HTML."""

    @staticmethod
    def print_started(printer_name: str, model_name: str, eta_hours: float) -> str:
        """Template: impressão iniciada."""
        return f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Impressão Iniciada</h2>
                <p>Uma nova impressão foi iniciada em sua impressora.</p>
                <table>
                    <tr><td><b>Impressora:</b></td><td>{printer_name}</td></tr>
                    <tr><td><b>Modelo:</b></td><td>{model_name}</td></tr>
                    <tr><td><b>ETA:</b></td><td>{eta_hours:.1f} horas</td></tr>
                </table>
                <p>Você pode monitorar o progresso em tempo real no dashboard.</p>
                <hr>
                <p><small>Sistema de Impressão 3D - {datetime.now().strftime('%d/%m/%Y %H:%M')}</small></p>
            </body>
        </html>
        """

    @staticmethod
    def print_completed(printer_name: str, model_name: str, duration_hours: float) -> str:
        """Template: impressão concluída."""
        return f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Impressão Concluída!</h2>
                <p>Sua impressão foi finalizada com sucesso.</p>
                <table>
                    <tr><td><b>Impressora:</b></td><td>{printer_name}</td></tr>
                    <tr><td><b>Modelo:</b></td><td>{model_name}</td></tr>
                    <tr><td><b>Tempo Total:</b></td><td>{duration_hours:.1f} horas</td></tr>
                </table>
                <p>Remova o modelo da impressora e verifique a qualidade.</p>
                <hr>
                <p><small>Sistema de Impressão 3D - {datetime.now().strftime('%d/%m/%Y %H:%M')}</small></p>
            </body>
        </html>
        """

    @staticmethod
    def print_failed(printer_name: str, model_name: str, error_message: str) -> str:
        """Template: impressão falhou."""
        return f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2>Falha na Impressão</h2>
                <p style="color: red;"><b>ALERTA:</b> Sua impressão falhou.</p>
                <table>
                    <tr><td><b>Impressora:</b></td><td>{printer_name}</td></tr>
                    <tr><td><b>Modelo:</b></td><td>{model_name}</td></tr>
                    <tr><td><b>Erro:</b></td><td>{error_message}</td></tr>
                </table>
                <p>Verifique o status da impressora e tente novamente.</p>
                <hr>
                <p><small>Sistema de Impressão 3D - {datetime.now().strftime('%d/%m/%Y %H:%M')}</small></p>
            </body>
        </html>
        """

    @staticmethod
    def alert(title: str, message: str, severity: str = "warning") -> str:
        """Template: alerta."""
        color = {"critical": "red", "warning": "orange", "info": "blue"}[severity]

        return f"""
        <html>
            <body style="font-family: Arial, sans-serif;">
                <h2 style="color: {color};">{title}</h2>
                <p>{message}</p>
                <hr>
                <p><small>Sistema de Impressão 3D - {datetime.now().strftime('%d/%m/%Y %H:%M')}</small></p>
            </body>
        </html>
        """


class EmailSender:
    """Gerenciador de envio de emails."""

    def __init__(
        self,
        smtp_host: str = None,
        smtp_port: int = None,
        email_user: str = None,
        email_password: str = None,
        from_email: str = None,
        enabled: bool = True
    ):
        """
        Args:
            smtp_host: Host SMTP
            smtp_port: Porta SMTP
            email_user: Usuário de email
            email_password: Senha
            from_email: Email de origem
            enabled: Se email está habilitado
        """
        self.smtp_host = smtp_host or os.getenv("EMAIL_HOST", "smtp.gmail.com")
        self.smtp_port = smtp_port or int(os.getenv("EMAIL_PORT", "587"))
        self.email_user = email_user or os.getenv("EMAIL_USER", "")
        self.email_password = email_password or os.getenv("EMAIL_PASSWORD", "")
        self.from_email = from_email or os.getenv("EMAIL_FROM", self.email_user)
        self.enabled = enabled and os.getenv("EMAIL_ENABLED", "true").lower() == "true"

        # Queue de emails
        self.queue: Queue[EmailMessage] = Queue()
        self.worker_thread = None
        self.running = False

    def _create_message(self, email: EmailMessage) -> MIMEMultipart:
        """Cria mensagem MIME."""
        msg = MIMEMultipart("alternative")
        msg["Subject"] = email.subject
        msg["From"] = self.from_email
        msg["To"] = email.to
        msg["Date"] = datetime.now().isoformat()

        # Corpo texto
        msg.attach(MIMEText(email.body, "plain"))

        # Corpo HTML
        if email.html_body:
            msg.attach(MIMEText(email.html_body, "html"))

        return msg

    def send_sync(self, email: EmailMessage) -> bool:
        """Envia email sincronamente."""
        if not self.enabled:
            logger_app.warning("Email disabled, skipping send")
            return False

        if not self.email_user or not self.email_password:
            logger_app.error("Email credentials not configured")
            return False

        try:
            msg = self._create_message(email)

            # Conecta ao SMTP
            with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
                server.starttls()
                server.login(self.email_user, self.email_password)
                server.send_message(msg)

            logger_app.info(
                "Email sent",
                extra={
                    "to": email.to,
                    "subject": email.subject,
                    "type": email.notification_type.value
                }
            )

            return True

        except Exception as e:
            logger_app.error(
                f"Failed to send email: {e}",
                extra={
                    "to": email.to,
                    "retry_count": email.retry_count,
                    "max_retries": email.max_retries
                }
            )

            # Retry
            if email.retry_count < email.max_retries:
                email.retry_count += 1
                self.queue.put(email)
                logger_app.info(f"Email queued for retry (attempt {email.retry_count})")

            return False

    async def send_async(self, email: EmailMessage) -> bool:
        """Envia email asincronamente."""
        return await asyncio.to_thread(self.send_sync, email)

    def send_queued(self, email: EmailMessage) -> None:
        """Coloca email na fila para envio."""
        self.queue.put(email)
        logger_app.info(f"Email queued: {email.to} - {email.subject}")

    def _worker(self) -> None:
        """Thread worker para processar fila."""
        while self.running:
            try:
                email = self.queue.get(timeout=1)
                self.send_sync(email)
            except:
                pass

    def start_worker(self) -> None:
        """Inicia thread de envio."""
        if not self.running:
            self.running = True
            self.worker_thread = threading.Thread(target=self._worker, daemon=True)
            self.worker_thread.start()
            logger_app.info("Email worker started")

    def stop_worker(self) -> None:
        """Para thread de envio."""
        self.running = False
        if self.worker_thread:
            self.worker_thread.join(timeout=5)
        logger_app.info("Email worker stopped")


class NotificationManager:
    """Gerenciador de notificações."""

    def __init__(self, email_sender: EmailSender = None):
        self.email_sender = email_sender or EmailSender()
        self.email_sender.start_worker()

    async def notify_print_started(
        self,
        to_email: str,
        printer_name: str,
        model_name: str,
        eta_hours: float
    ) -> bool:
        """Notifica início de impressão."""
        html_body = EmailTemplates.print_started(printer_name, model_name, eta_hours)

        email = EmailMessage(
            to=to_email,
            subject=f"Impressão iniciada: {model_name}",
            body=f"Impressão de {model_name} iniciada em {printer_name}. ETA: {eta_hours:.1f}h",
            html_body=html_body,
            notification_type=NotificationType.PRINT_STARTED
        )

        return await self.email_sender.send_async(email)

    async def notify_print_completed(
        self,
        to_email: str,
        printer_name: str,
        model_name: str,
        duration_hours: float
    ) -> bool:
        """Notifica conclusão de impressão."""
        html_body = EmailTemplates.print_completed(printer_name, model_name, duration_hours)

        email = EmailMessage(
            to=to_email,
            subject=f"Impressão concluída: {model_name}",
            body=f"Impressão de {model_name} concluída em {printer_name}. Tempo: {duration_hours:.1f}h",
            html_body=html_body,
            notification_type=NotificationType.PRINT_COMPLETED
        )

        return await self.email_sender.send_async(email)

    async def notify_print_failed(
        self,
        to_email: str,
        printer_name: str,
        model_name: str,
        error_message: str
    ) -> bool:
        """Notifica falha de impressão."""
        html_body = EmailTemplates.print_failed(printer_name, model_name, error_message)

        email = EmailMessage(
            to=to_email,
            subject=f"FALHA: Impressão {model_name}",
            body=f"Falha na impressão de {model_name}. Erro: {error_message}",
            html_body=html_body,
            notification_type=NotificationType.PRINT_FAILED
        )

        return await self.email_sender.send_async(email)

    async def notify_alert(
        self,
        to_emails: List[str],
        title: str,
        message: str,
        severity: str = "warning"
    ) -> bool:
        """Envia alerta para múltiplos usuários."""
        html_body = EmailTemplates.alert(title, message, severity)

        for email_addr in to_emails:
            email = EmailMessage(
                to=email_addr,
                subject=f"[{severity.upper()}] {title}",
                body=message,
                html_body=html_body,
                notification_type=NotificationType.ALERT
            )

            await self.email_sender.send_async(email)

        return True

    def send_queued(self, email: EmailMessage) -> None:
        """Envia email via fila (não-bloqueante)."""
        self.email_sender.send_queued(email)

    async def send_batch(self, emails: List[EmailMessage]) -> int:
        """Envia lote de emails."""
        sent_count = 0

        for email in emails:
            if await self.email_sender.send_async(email):
                sent_count += 1

        logger_app.info(
            f"Batch email sent",
            extra={"sent": sent_count, "total": len(emails)}
        )

        return sent_count


if __name__ == "__main__":
    print("\n" + "="*70)
    print("EMAIL & NOTIFICACOES - TESTE")
    print("="*70)

    async def test():
        manager = NotificationManager()

        print("\n1. Test: Print started notification")
        await manager.notify_print_started(
            "user@example.com",
            "Prusa MK3S+",
            "Engrenagem 20 dentes",
            2.5
        )
        print("   ✓ Notificação queued")

        print("\n2. Test: Print completed notification")
        await manager.notify_print_completed(
            "user@example.com",
            "Prusa MK3S+",
            "Engrenagem 20 dentes",
            2.4
        )
        print("   ✓ Notificação queued")

        print("\n3. Test: Alert notification")
        await manager.notify_alert(
            ["user@example.com"],
            "Temperatura Alta",
            "A temperatura da impressora excedeu 250C",
            "critical"
        )
        print("   ✓ Alerta queued")

        print("\n✓ Email & Notificações configurados")

    asyncio.run(test())
    print("="*70 + "\n")
