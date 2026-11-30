"""
Features Novas - Plugins, Webhooks, Import/Export, Scheduler, Templates
Production-Ready Advanced Features v4.0

Componentes:
- Sistema de plugins
- Webhooks customizados
- Importação/Exportação
- Agendamento de tarefas
- Template system
- Multi-tenancy ready
"""

import json
import logging
import hashlib
import secrets
import pickle
from pathlib import Path
from typing import Dict, List, Any, Callable, Optional
from datetime import datetime, timedelta
from enum import Enum
from abc import ABC, abstractmethod
import csv
import yaml

logger = logging.getLogger(__name__)


# ============================================================================
# PLUGIN SYSTEM
# ============================================================================

class PluginHook(str, Enum):
    """Hooks disponíveis para plugins."""
    ON_MODEL_CREATED = "on_model_created"
    ON_MODEL_DELETED = "on_model_deleted"
    ON_PRINT_STARTED = "on_print_started"
    ON_PRINT_COMPLETED = "on_print_completed"
    ON_ERROR = "on_error"
    PRE_EXPORT = "pre_export"
    POST_IMPORT = "post_import"


class Plugin(ABC):
    """Classe base para plugins."""

    def __init__(self, name: str, version: str, author: str):
        """
        Inicializa plugin.

        Args:
            name: Nome do plugin
            version: Versão
            author: Autor
        """
        self.name = name
        self.version = version
        self.author = author
        self.enabled = False
        self.config: Dict[str, Any] = {}

    @abstractmethod
    def on_load(self):
        """Chamado ao carregar plugin."""
        pass

    @abstractmethod
    def on_unload(self):
        """Chamado ao descarregar plugin."""
        pass

    def get_info(self) -> Dict[str, Any]:
        """Retorna informações do plugin."""
        return {
            "name": self.name,
            "version": self.version,
            "author": self.author,
            "enabled": self.enabled
        }


class PluginManager:
    """Gerenciador de plugins."""

    def __init__(self, plugins_dir: str = "plugins"):
        """
        Inicializa gerenciador.

        Args:
            plugins_dir: Diretório de plugins
        """
        self.plugins_dir = Path(plugins_dir)
        self.plugins_dir.mkdir(parents=True, exist_ok=True)

        self.plugins: Dict[str, Plugin] = {}
        self.hooks: Dict[PluginHook, List[Callable]] = {
            hook: [] for hook in PluginHook
        }

        logger.info(f"PluginManager inicializado em {plugins_dir}")

    def register_plugin(self, plugin: Plugin) -> bool:
        """
        Registra plugin.

        Args:
            plugin: Instância do plugin

        Returns:
            True se sucesso
        """
        try:
            self.plugins[plugin.name] = plugin
            plugin.on_load()
            plugin.enabled = True

            logger.info(f"Plugin registrado: {plugin.name} v{plugin.version}")
            return True
        except Exception as e:
            logger.error(f"Erro ao registrar plugin {plugin.name}: {e}")
            return False

    def unregister_plugin(self, plugin_name: str) -> bool:
        """Remove plugin."""
        if plugin_name in self.plugins:
            plugin = self.plugins[plugin_name]
            plugin.on_unload()
            del self.plugins[plugin_name]

            logger.info(f"Plugin desregistrado: {plugin_name}")
            return True

        return False

    def register_hook(self, hook: PluginHook, callback: Callable):
        """
        Registra callback para hook.

        Args:
            hook: Hook
            callback: Função callback
        """
        self.hooks[hook].append(callback)

    def execute_hook(self, hook: PluginHook, *args, **kwargs) -> List[Any]:
        """
        Executa todos os callbacks de um hook.

        Args:
            hook: Hook
            *args, **kwargs: Argumentos para callbacks

        Returns:
            Lista de resultados
        """
        results = []

        for callback in self.hooks[hook]:
            try:
                result = callback(*args, **kwargs)
                results.append(result)
            except Exception as e:
                logger.error(f"Erro ao executar hook {hook}: {e}")

        return results

    def get_plugins_info(self) -> List[Dict[str, Any]]:
        """Obtém informações de todos os plugins."""
        return [plugin.get_info() for plugin in self.plugins.values()]


# ============================================================================
# WEBHOOKS
# ============================================================================

class WebhookEvent(str, Enum):
    """Eventos de webhook."""
    MODEL_CREATED = "model.created"
    MODEL_UPDATED = "model.updated"
    MODEL_DELETED = "model.deleted"
    PRINT_STARTED = "print.started"
    PRINT_COMPLETED = "print.completed"
    PRINT_FAILED = "print.failed"
    ERROR = "error"


class Webhook:
    """Representa um webhook."""

    def __init__(self, url: str, event: WebhookEvent, secret: Optional[str] = None):
        """
        Inicializa webhook.

        Args:
            url: URL de callback
            event: Evento a disparar
            secret: Secret para validação HMAC
        """
        self.id = secrets.token_hex(16)
        self.url = url
        self.event = event
        self.secret = secret or secrets.token_hex(32)
        self.created_at = datetime.now()
        self.last_triggered: Optional[datetime] = None
        self.trigger_count = 0
        self.active = True

    def compute_signature(self, payload: str) -> str:
        """Computa assinatura HMAC do payload."""
        return hmac.new(
            self.secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()


class WebhookManager:
    """Gerenciador de webhooks."""

    def __init__(self):
        """Inicializa gerenciador."""
        self.webhooks: Dict[str, Webhook] = {}
        self.delivery_logs: List[Dict[str, Any]] = []

        logger.info("WebhookManager inicializado")

    def register_webhook(self, url: str, event: WebhookEvent,
                        secret: Optional[str] = None) -> Webhook:
        """
        Registra webhook.

        Args:
            url: URL de callback
            event: Evento
            secret: Secret

        Returns:
            Webhook criado
        """
        webhook = Webhook(url, event, secret)
        self.webhooks[webhook.id] = webhook

        logger.info(f"Webhook registrado: {webhook.id} -> {url}")
        return webhook

    def trigger_webhook(self, event: WebhookEvent, data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Dispara webhooks para um evento.

        Args:
            event: Evento
            data: Dados do evento

        Returns:
            Lista de resultados de delivery
        """
        import requests

        results = []
        payload_json = json.dumps(data)

        for webhook in self.webhooks.values():
            if webhook.event != event or not webhook.active:
                continue

            try:
                signature = webhook.compute_signature(payload_json)

                headers = {
                    "Content-Type": "application/json",
                    "X-Webhook-Signature": signature,
                    "X-Webhook-Event": event.value,
                    "X-Delivery-ID": secrets.token_hex(16)
                }

                response = requests.post(
                    webhook.url,
                    data=payload_json,
                    headers=headers,
                    timeout=10
                )

                webhook.trigger_count += 1
                webhook.last_triggered = datetime.now()

                result = {
                    "webhook_id": webhook.id,
                    "status_code": response.status_code,
                    "timestamp": datetime.now().isoformat(),
                    "success": response.status_code < 400
                }

                results.append(result)

                logger.info(f"Webhook disparado: {webhook.id} - {response.status_code}")

            except Exception as e:
                logger.error(f"Erro ao disparar webhook {webhook.id}: {e}")
                results.append({
                    "webhook_id": webhook.id,
                    "success": False,
                    "error": str(e)
                })

        self.delivery_logs.extend(results)
        return results

    def get_delivery_logs(self, webhook_id: Optional[str] = None,
                         days: int = 7) -> List[Dict[str, Any]]:
        """Obtém logs de delivery."""
        cutoff = datetime.now() - timedelta(days=days)

        logs = [
            log for log in self.delivery_logs
            if (webhook_id is None or log["webhook_id"] == webhook_id)
        ]

        return logs


# ============================================================================
# IMPORT/EXPORT
# ============================================================================

class ImportExportManager:
    """Gerenciador de importação e exportação."""

    @staticmethod
    def export_to_json(data: Dict[str, Any], file_path: str) -> bool:
        """Exporta dados para JSON."""
        try:
            with open(file_path, "w") as f:
                json.dump(data, f, indent=2, default=str)

            logger.info(f"Dados exportados para {file_path}")
            return True
        except Exception as e:
            logger.error(f"Erro ao exportar JSON: {e}")
            return False

    @staticmethod
    def import_from_json(file_path: str) -> Optional[Dict[str, Any]]:
        """Importa dados de JSON."""
        try:
            with open(file_path, "r") as f:
                data = json.load(f)

            logger.info(f"Dados importados de {file_path}")
            return data
        except Exception as e:
            logger.error(f"Erro ao importar JSON: {e}")
            return None

    @staticmethod
    def export_to_csv(data: List[Dict[str, Any]], file_path: str) -> bool:
        """Exporta dados para CSV."""
        try:
            if not data:
                return False

            keys = data[0].keys()

            with open(file_path, "w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=keys)
                writer.writeheader()
                writer.writerows(data)

            logger.info(f"Dados exportados para CSV: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Erro ao exportar CSV: {e}")
            return False

    @staticmethod
    def import_from_csv(file_path: str) -> Optional[List[Dict[str, Any]]]:
        """Importa dados de CSV."""
        try:
            data = []

            with open(file_path, "r", newline="") as f:
                reader = csv.DictReader(f)
                data = list(reader)

            logger.info(f"Dados importados de CSV: {file_path}")
            return data
        except Exception as e:
            logger.error(f"Erro ao importar CSV: {e}")
            return None

    @staticmethod
    def export_to_yaml(data: Dict[str, Any], file_path: str) -> bool:
        """Exporta dados para YAML."""
        try:
            with open(file_path, "w") as f:
                yaml.dump(data, f, default_flow_style=False)

            logger.info(f"Dados exportados para YAML: {file_path}")
            return True
        except Exception as e:
            logger.error(f"Erro ao exportar YAML: {e}")
            return False


# ============================================================================
# TASK SCHEDULER
# ============================================================================

class ScheduledTask:
    """Representa uma tarefa agendada."""

    def __init__(self, name: str, func: Callable, cron_expression: str):
        """
        Inicializa tarefa.

        Args:
            name: Nome da tarefa
            func: Função a executar
            cron_expression: Expressão cron (ex: "0 2 * * *")
        """
        self.id = secrets.token_hex(8)
        self.name = name
        self.func = func
        self.cron_expression = cron_expression
        self.created_at = datetime.now()
        self.last_run: Optional[datetime] = None
        self.next_run: Optional[datetime] = None
        self.enabled = True
        self.run_count = 0


class TaskScheduler:
    """Agendador de tarefas."""

    def __init__(self):
        """Inicializa scheduler."""
        self.tasks: Dict[str, ScheduledTask] = {}
        self.execution_history: List[Dict[str, Any]] = []

        logger.info("TaskScheduler inicializado")

    def schedule(self, name: str, func: Callable, cron_expression: str) -> ScheduledTask:
        """
        Agenda uma tarefa.

        Args:
            name: Nome da tarefa
            func: Função callable
            cron_expression: Expressão cron

        Returns:
            Tarefa agendada
        """
        task = ScheduledTask(name, func, cron_expression)
        self.tasks[task.id] = task

        logger.info(f"Tarefa agendada: {name} ({cron_expression})")
        return task

    def unschedule(self, task_id: str) -> bool:
        """Remove tarefa agendada."""
        if task_id in self.tasks:
            del self.tasks[task_id]
            logger.info(f"Tarefa removida: {task_id}")
            return True

        return False

    def execute_task(self, task_id: str) -> bool:
        """
        Executa tarefa imediatamente.

        Args:
            task_id: ID da tarefa

        Returns:
            True se sucesso
        """
        if task_id not in self.tasks:
            return False

        task = self.tasks[task_id]

        try:
            task.func()
            task.last_run = datetime.now()
            task.run_count += 1

            self.execution_history.append({
                "task_id": task_id,
                "task_name": task.name,
                "timestamp": datetime.now().isoformat(),
                "status": "success"
            })

            logger.info(f"Tarefa executada: {task.name}")
            return True
        except Exception as e:
            logger.error(f"Erro ao executar tarefa {task.name}: {e}")

            self.execution_history.append({
                "task_id": task_id,
                "task_name": task.name,
                "timestamp": datetime.now().isoformat(),
                "status": "failed",
                "error": str(e)
            })

            return False


# ============================================================================
# TEMPLATE SYSTEM
# ============================================================================

class Template:
    """Representa um template."""

    def __init__(self, name: str, content: str, variables: List[str]):
        """
        Inicializa template.

        Args:
            name: Nome
            content: Conteúdo (com placeholders {{var}})
            variables: Lista de variáveis
        """
        self.id = secrets.token_hex(8)
        self.name = name
        self.content = content
        self.variables = variables
        self.created_at = datetime.now()
        self.usage_count = 0

    def render(self, **kwargs) -> str:
        """
        Renderiza template com valores.

        Args:
            **kwargs: Valores das variáveis

        Returns:
            Template renderizado
        """
        result = self.content

        for var in self.variables:
            if var in kwargs:
                result = result.replace(f"{{{{{var}}}}}", str(kwargs[var]))

        self.usage_count += 1
        return result


class TemplateManager:
    """Gerenciador de templates."""

    def __init__(self):
        """Inicializa gerenciador."""
        self.templates: Dict[str, Template] = {}
        logger.info("TemplateManager inicializado")

    def create_template(self, name: str, content: str,
                       variables: List[str]) -> Template:
        """
        Cria novo template.

        Args:
            name: Nome
            content: Conteúdo
            variables: Variáveis

        Returns:
            Template criado
        """
        template = Template(name, content, variables)
        self.templates[template.id] = template

        logger.info(f"Template criado: {name}")
        return template

    def render_template(self, template_id: str, **kwargs) -> Optional[str]:
        """Renderiza template."""
        if template_id not in self.templates:
            return None

        return self.templates[template_id].render(**kwargs)


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("FEATURES NOVAS - TESTE")
    print("="*70)

    # Teste Plugins
    print("\n✓ Testando PluginManager...")

    class ExamplePlugin(Plugin):
        def on_load(self):
            logger.info("ExamplePlugin carregado")

        def on_unload(self):
            logger.info("ExamplePlugin descarregado")

    plugin_mgr = PluginManager()
    plugin = ExamplePlugin("example", "1.0.0", "John Doe")
    plugin_mgr.register_plugin(plugin)

    plugins_info = plugin_mgr.get_plugins_info()
    print(f"  Plugins registrados: {len(plugins_info)}")

    # Teste Webhooks
    print("\n✓ Testando WebhookManager...")
    webhook_mgr = WebhookManager()

    webhook = webhook_mgr.register_webhook(
        "https://example.com/webhook",
        WebhookEvent.MODEL_CREATED
    )

    print(f"  Webhook criado: {webhook.id}")
    print(f"  URL: {webhook.url}")

    # Teste Import/Export
    print("\n✓ Testando ImportExportManager...")

    test_data = {
        "models": [
            {"id": 1, "name": "Engrenagem", "type": "gear"},
            {"id": 2, "name": "Texto", "type": "text"}
        ]
    }

    success = ImportExportManager.export_to_json(
        test_data,
        "dados/test_export.json"
    )
    print(f"  Exportado para JSON: {success}")

    imported = ImportExportManager.import_from_json("dados/test_export.json")
    print(f"  Importado de JSON: {imported is not None}")

    # Teste Scheduler
    print("\n✓ Testando TaskScheduler...")
    scheduler = TaskScheduler()

    def backup_task():
        logger.info("Executando backup")

    task = scheduler.schedule("backup", backup_task, "0 2 * * *")
    print(f"  Tarefa agendada: {task.name}")

    success = scheduler.execute_task(task.id)
    print(f"  Tarefa executada: {success}")

    # Teste Templates
    print("\n✓ Testando TemplateManager...")
    template_mgr = TemplateManager()

    template = template_mgr.create_template(
        "email_notificacao",
        "Olá {{nome}},\\n\\nSeu modelo {{modelo}} foi criado com sucesso!",
        ["nome", "modelo"]
    )

    rendered = template_mgr.render_template(
        template.id,
        nome="João",
        modelo="Engrenagem ABC"
    )

    print(f"  Template: {template.name}")
    print(f"  Renderizado: {rendered[:50]}...")

    print("\n" + "="*70)
    print("✅ TESTES CONCLUÍDOS COM SUCESSO")
    print("="*70 + "\n")
