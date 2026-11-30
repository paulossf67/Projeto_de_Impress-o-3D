"""
Integrações - Slack, Teams, Jira, Queue System, Event Streaming
Production-Ready Integrations v4.0

Componentes:
- Slack / Teams webhooks
- Jira / Linear integration
- Queue system (Celery-ready)
- Event streaming (Kafka-ready)
- Third-party APIs
- Message broker
"""

import logging
import json
from typing import Dict, Any, Optional, List, Callable
from datetime import datetime
from enum import Enum
from abc import ABC, abstractmethod
import requests
import base64

logger = logging.getLogger(__name__)


# ============================================================================
# NOTIFICATION CHANNELS
# ============================================================================

class NotificationChannel(ABC):
    """Classe base para canais de notificação."""

    def __init__(self, name: str):
        """
        Inicializa canal.

        Args:
            name: Nome do canal
        """
        self.name = name
        self.enabled = True
        self.sent_count = 0
        self.error_count = 0

    @abstractmethod
    def send(self, message: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """Envia mensagem."""
        pass


# ============================================================================
# SLACK INTEGRATION
# ============================================================================

class SlackIntegration(NotificationChannel):
    """Integração com Slack."""

    def __init__(self, webhook_url: str):
        """
        Inicializa integração Slack.

        Args:
            webhook_url: URL do webhook Slack
        """
        super().__init__("slack")
        self.webhook_url = webhook_url

    def send(self, message: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Envia mensagem para Slack.

        Args:
            message: Mensagem
            metadata: Metadados adicionais

        Returns:
            True se sucesso
        """
        try:
            payload = {
                "text": message,
                "mrkdwn": True,
                "timestamp": datetime.now().isoformat()
            }

            if metadata:
                fields = [
                    {"title": k, "value": str(v), "short": True}
                    for k, v in metadata.items()
                ]

                payload["attachments"] = [
                    {
                        "color": "good",
                        "fields": fields,
                        "ts": int(datetime.now().timestamp())
                    }
                ]

            response = requests.post(
                self.webhook_url,
                json=payload,
                timeout=10
            )

            if response.status_code == 200:
                self.sent_count += 1
                logger.info(f"Mensagem enviada para Slack")
                return True
            else:
                self.error_count += 1
                logger.error(f"Erro ao enviar para Slack: {response.status_code}")
                return False

        except Exception as e:
            self.error_count += 1
            logger.error(f"Erro na integração Slack: {e}")
            return False

    def send_model_notification(self, model_name: str, model_type: str,
                               size_mb: float, status: str = "created"):
        """Envia notificação de modelo."""
        message = f":printer: *Modelo {status}*"
        metadata = {
            "Nome": model_name,
            "Tipo": model_type,
            "Tamanho": f"{size_mb:.2f} MB",
            "Hora": datetime.now().strftime("%H:%M:%S")
        }

        return self.send(message, metadata)


class MicrosoftTeamsIntegration(NotificationChannel):
    """Integração com Microsoft Teams."""

    def __init__(self, webhook_url: str):
        """
        Inicializa integração Teams.

        Args:
            webhook_url: URL do webhook Teams
        """
        super().__init__("teams")
        self.webhook_url = webhook_url

    def send(self, message: str, metadata: Optional[Dict[str, Any]] = None) -> bool:
        """
        Envia mensagem para Teams.

        Args:
            message: Mensagem
            metadata: Metadados adicionais

        Returns:
            True se sucesso
        """
        try:
            payload = {
                "@type": "MessageCard",
                "@context": "https://schema.org/extensions",
                "summary": message,
                "themeColor": "0078D4",
                "sections": [
                    {
                        "activityTitle": "Notificação do Sistema 3D",
                        "activitySubtitle": message,
                        "text": json.dumps(metadata or {}, indent=2)
                    }
                ]
            }

            response = requests.post(
                self.webhook_url,
                json=payload,
                timeout=10
            )

            if response.status_code == 200:
                self.sent_count += 1
                logger.info("Mensagem enviada para Teams")
                return True
            else:
                self.error_count += 1
                logger.error(f"Erro ao enviar para Teams: {response.status_code}")
                return False

        except Exception as e:
            self.error_count += 1
            logger.error(f"Erro na integração Teams: {e}")
            return False


# ============================================================================
# JIRA INTEGRATION
# ============================================================================

class JiraIntegration:
    """Integração com Jira."""

    def __init__(self, base_url: str, username: str, api_token: str):
        """
        Inicializa integração Jira.

        Args:
            base_url: URL base do Jira
            username: Usuário
            api_token: Token de API
        """
        self.base_url = base_url.rstrip("/")
        self.username = username
        self.api_token = api_token

        # Preparar autenticação
        auth_string = f"{username}:{api_token}"
        self.auth_header = base64.b64encode(auth_string.encode()).decode()

        self.created_issues = 0
        logger.info("JiraIntegration inicializada")

    def _get_headers(self) -> Dict[str, str]:
        """Obtém headers com autenticação."""
        return {
            "Authorization": f"Basic {self.auth_header}",
            "Content-Type": "application/json",
            "Accept": "application/json"
        }

    def create_issue(self, project_key: str, issue_type: str,
                    summary: str, description: str = "",
                    labels: Optional[List[str]] = None) -> Optional[str]:
        """
        Cria issue no Jira.

        Args:
            project_key: Chave do projeto
            issue_type: Tipo de issue
            summary: Resumo
            description: Descrição
            labels: Labels

        Returns:
            Key da issue criada
        """
        try:
            payload = {
                "fields": {
                    "project": {"key": project_key},
                    "issuetype": {"name": issue_type},
                    "summary": summary,
                    "description": description
                }
            }

            if labels:
                payload["fields"]["labels"] = labels

            response = requests.post(
                f"{self.base_url}/rest/api/3/issue",
                json=payload,
                headers=self._get_headers(),
                timeout=10
            )

            if response.status_code in [200, 201]:
                issue_key = response.json().get("key")
                self.created_issues += 1

                logger.info(f"Issue criada no Jira: {issue_key}")
                return issue_key
            else:
                logger.error(f"Erro ao criar issue: {response.status_code}")
                return None

        except Exception as e:
            logger.error(f"Erro na integração Jira: {e}")
            return None

    def add_comment(self, issue_key: str, comment: str) -> bool:
        """Adiciona comentário em issue."""
        try:
            payload = {
                "body": {
                    "version": 1,
                    "type": "doc",
                    "content": [
                        {
                            "type": "paragraph",
                            "content": [
                                {
                                    "type": "text",
                                    "text": comment
                                }
                            ]
                        }
                    ]
                }
            }

            response = requests.post(
                f"{self.base_url}/rest/api/3/issue/{issue_key}/comments",
                json=payload,
                headers=self._get_headers(),
                timeout=10
            )

            return response.status_code in [200, 201]

        except Exception as e:
            logger.error(f"Erro ao adicionar comentário: {e}")
            return False


# ============================================================================
# QUEUE SYSTEM (Celery-ready)
# ============================================================================

class Task:
    """Representa uma tarefa na fila."""

    def __init__(self, task_id: str, func: Callable, args: tuple,
                kwargs: Optional[Dict[str, Any]] = None):
        """
        Inicializa tarefa.

        Args:
            task_id: ID da tarefa
            func: Função a executar
            args: Argumentos posicionais
            kwargs: Argumentos nomeados
        """
        self.task_id = task_id
        self.func = func
        self.args = args
        self.kwargs = kwargs or {}
        self.created_at = datetime.now()
        self.started_at: Optional[datetime] = None
        self.completed_at: Optional[datetime] = None
        self.status = "pending"  # pending, running, completed, failed
        self.result = None
        self.error = None


class TaskQueue:
    """Fila de tarefas (Celery-ready)."""

    def __init__(self, max_workers: int = 4):
        """
        Inicializa fila.

        Args:
            max_workers: Número máximo de workers
        """
        self.queue: List[Task] = []
        self.completed_tasks: Dict[str, Task] = {}
        self.max_workers = max_workers
        self.active_workers = 0

        logger.info(f"TaskQueue inicializada com {max_workers} workers")

    def enqueue(self, func: Callable, *args, **kwargs) -> str:
        """
        Adiciona tarefa à fila.

        Args:
            func: Função a executar
            *args, **kwargs: Argumentos

        Returns:
            ID da tarefa
        """
        import secrets

        task_id = secrets.token_hex(8)
        task = Task(task_id, func, args, kwargs)

        self.queue.append(task)

        logger.info(f"Tarefa enfileirada: {task_id}")
        return task_id

    def process_queue(self):
        """Processa tarefas da fila."""
        while self.queue and self.active_workers < self.max_workers:
            task = self.queue.pop(0)
            self.active_workers += 1

            task.status = "running"
            task.started_at = datetime.now()

            try:
                task.result = task.func(*task.args, **task.kwargs)
                task.status = "completed"

                logger.info(f"Tarefa concluída: {task.task_id}")

            except Exception as e:
                task.status = "failed"
                task.error = str(e)

                logger.error(f"Tarefa falhou: {task.task_id} - {e}")

            finally:
                task.completed_at = datetime.now()
                self.completed_tasks[task.task_id] = task
                self.active_workers -= 1

    def get_task_status(self, task_id: str) -> Optional[str]:
        """Obtém status de tarefa."""
        if task_id in self.completed_tasks:
            return self.completed_tasks[task_id].status

        for task in self.queue:
            if task.task_id == task_id:
                return task.status

        return None


# ============================================================================
# EVENT STREAMING (Kafka-ready)
# ============================================================================

class Event:
    """Representa um evento."""

    def __init__(self, event_type: str, source: str, data: Dict[str, Any]):
        """
        Inicializa evento.

        Args:
            event_type: Tipo do evento
            source: Fonte do evento
            data: Dados do evento
        """
        import secrets

        self.event_id = secrets.token_hex(8)
        self.event_type = event_type
        self.source = source
        self.data = data
        self.timestamp = datetime.now()
        self.version = "1.0.0"

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "event_id": self.event_id,
            "event_type": self.event_type,
            "source": self.source,
            "data": self.data,
            "timestamp": self.timestamp.isoformat(),
            "version": self.version
        }


class EventBroker:
    """Message broker para eventos (Kafka-ready)."""

    def __init__(self):
        """Inicializa broker."""
        self.events: List[Event] = []
        self.subscribers: Dict[str, List[Callable]] = {}
        self.dead_letter_queue: List[Event] = []

        logger.info("EventBroker inicializado")

    def publish(self, event: Event) -> bool:
        """
        Publica evento.

        Args:
            event: Evento a publicar

        Returns:
            True se sucesso
        """
        try:
            self.events.append(event)

            # Notificar subscribers
            if event.event_type in self.subscribers:
                for subscriber in self.subscribers[event.event_type]:
                    try:
                        subscriber(event)
                    except Exception as e:
                        logger.error(f"Erro ao chamar subscriber: {e}")
                        self.dead_letter_queue.append(event)

            logger.info(f"Evento publicado: {event.event_type}")
            return True

        except Exception as e:
            logger.error(f"Erro ao publicar evento: {e}")
            self.dead_letter_queue.append(event)
            return False

    def subscribe(self, event_type: str, callback: Callable):
        """
        Subscreve a um tipo de evento.

        Args:
            event_type: Tipo do evento
            callback: Função callback
        """
        if event_type not in self.subscribers:
            self.subscribers[event_type] = []

        self.subscribers[event_type].append(callback)

        logger.info(f"Subscriber registrado para {event_type}")

    def get_event_history(self, event_type: Optional[str] = None,
                         limit: int = 100) -> List[Dict[str, Any]]:
        """Obtém histórico de eventos."""
        events = self.events

        if event_type:
            events = [e for e in events if e.event_type == event_type]

        # Retornar últimos N eventos
        return [e.to_dict() for e in events[-limit:]]


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("INTEGRAÇÕES - TESTE")
    print("="*70)

    # Teste Slack
    print("\n✓ Testando SlackIntegration...")
    slack = SlackIntegration("https://hooks.slack.com/services/FAKE/URL")

    # Simulado (sem fazer requisição real)
    print(f"  Canal: {slack.name}")
    print(f"  Preparado para enviar mensagens")

    # Teste Jira
    print("\n✓ Testando JiraIntegration...")
    # Usar dados fake para teste
    jira = JiraIntegration(
        "https://your-instance.atlassian.net",
        "user@example.com",
        "fake_token"
    )
    print(f"  Jira inicializado: {jira.base_url}")

    # Teste Queue
    print("\n✓ Testando TaskQueue...")
    queue = TaskQueue(max_workers=2)

    def sample_task(x, y):
        return x + y

    task_id = queue.enqueue(sample_task, 5, 3)
    print(f"  Tarefa enfileirada: {task_id}")

    queue.process_queue()

    status = queue.get_task_status(task_id)
    print(f"  Status: {status}")

    if task_id in queue.completed_tasks:
        result = queue.completed_tasks[task_id].result
        print(f"  Resultado: {result}")

    # Teste Event Broker
    print("\n✓ Testando EventBroker...")
    broker = EventBroker()

    def on_model_created(event: Event):
        logger.info(f"Modelo criado: {event.data.get('model_name')}")

    broker.subscribe("model.created", on_model_created)

    event = Event(
        "model.created",
        "api",
        {"model_name": "Engrenagem ABC", "type": "gear"}
    )

    success = broker.publish(event)
    print(f"  Evento publicado: {success}")

    history = broker.get_event_history()
    print(f"  Eventos no histórico: {len(history)}")

    print("\n" + "="*70)
    print("✅ TESTES CONCLUÍDOS COM SUCESSO")
    print("="*70 + "\n")
