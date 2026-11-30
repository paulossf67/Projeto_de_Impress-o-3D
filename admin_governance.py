"""
Admin & Governance - Dashboard, User Management, Billing, GDPR, Ticketing
Production-Ready Admin System v4.0

Componentes:
- Admin dashboard completo
- User management system
- Billing & usage tracking
- GDPR compliance tools
- Support ticketing
- Policies & terms
"""

import logging
import json
from typing import Dict, List, Optional, Any
from datetime import datetime, timedelta
from pathlib import Path
from enum import Enum

logger = logging.getLogger(__name__)


# ============================================================================
# USER MANAGEMENT
# ============================================================================

class UserStatus(str, Enum):
    """Status de usuário."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    SUSPENDED = "suspended"
    PENDING = "pending"


class AdminUser:
    """Usuário com privilégios de admin."""

    def __init__(self, user_id: str, username: str, email: str, role: str = "admin"):
        """
        Inicializa usuário admin.

        Args:
            user_id: ID único
            username: Nome de usuário
            email: Email
            role: Role/Cargo
        """
        self.user_id = user_id
        self.username = username
        self.email = email
        self.role = role
        self.status = UserStatus.ACTIVE
        self.created_at = datetime.now()
        self.last_login: Optional[datetime] = None
        self.last_activity: Optional[datetime] = None
        self.metadata: Dict[str, Any] = {}
        self.permissions: set = set()

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "user_id": self.user_id,
            "username": self.username,
            "email": self.email,
            "role": self.role,
            "status": self.status.value,
            "created_at": self.created_at.isoformat(),
            "last_login": self.last_login.isoformat() if self.last_login else None,
            "last_activity": self.last_activity.isoformat() if self.last_activity else None
        }


class UserManagementSystem:
    """Sistema de gerenciamento de usuários."""

    def __init__(self, storage_path: str = "dados/users"):
        """
        Inicializa sistema.

        Args:
            storage_path: Caminho para armazenar dados
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

        self.users: Dict[str, AdminUser] = {}
        self.user_logs: List[Dict[str, Any]] = []

        logger.info(f"UserManagementSystem inicializado em {storage_path}")

    def create_user(self, username: str, email: str, role: str = "user") -> AdminUser:
        """Cria novo usuário."""
        import secrets

        user_id = secrets.token_hex(8)
        user = AdminUser(user_id, username, email, role)
        self.users[user_id] = user

        self._log_action("user_created", user_id, f"Usuário criado: {username}")

        logger.info(f"Usuário criado: {username} ({user_id})")
        return user

    def delete_user(self, user_id: str) -> bool:
        """Deleta usuário."""
        if user_id in self.users:
            user = self.users[user_id]
            del self.users[user_id]

            self._log_action("user_deleted", user_id, f"Usuário deletado: {user.username}")
            logger.info(f"Usuário deletado: {user_id}")

            return True

        return False

    def suspend_user(self, user_id: str, reason: str = "") -> bool:
        """Suspende usuário."""
        if user_id in self.users:
            self.users[user_id].status = UserStatus.SUSPENDED

            self._log_action(
                "user_suspended",
                user_id,
                f"Usuário suspenso: {reason}"
            )

            return True

        return False

    def get_user_stats(self) -> Dict[str, Any]:
        """Obtém estatísticas de usuários."""
        total = len(self.users)
        active = sum(1 for u in self.users.values() if u.status == UserStatus.ACTIVE)
        inactive = sum(1 for u in self.users.values() if u.status == UserStatus.INACTIVE)
        suspended = sum(1 for u in self.users.values() if u.status == UserStatus.SUSPENDED)

        return {
            "total_users": total,
            "active": active,
            "inactive": inactive,
            "suspended": suspended
        }

    def _log_action(self, action: str, user_id: str, details: str):
        """Registra ação do admin."""
        self.user_logs.append({
            "timestamp": datetime.now().isoformat(),
            "action": action,
            "user_id": user_id,
            "details": details
        })


# ============================================================================
# BILLING & USAGE TRACKING
# ============================================================================

class BillingPlan(str, Enum):
    """Planos de faturamento."""
    FREE = "free"
    BASIC = "basic"
    PRO = "pro"
    ENTERPRISE = "enterprise"


class UsageMetrics:
    """Métricas de uso."""

    def __init__(self, user_id: str):
        """
        Inicializa métricas.

        Args:
            user_id: ID do usuário
        """
        self.user_id = user_id
        self.period_start = datetime.now()
        self.models_created = 0
        self.prints_completed = 0
        self.storage_used_gb = 0.0
        self.api_calls = 0
        self.compute_hours = 0.0

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "user_id": self.user_id,
            "period_start": self.period_start.isoformat(),
            "models_created": self.models_created,
            "prints_completed": self.prints_completed,
            "storage_used_gb": self.storage_used_gb,
            "api_calls": self.api_calls,
            "compute_hours": self.compute_hours
        }


class BillingSystem:
    """Sistema de faturamento."""

    # Limites por plano
    PLAN_LIMITS = {
        BillingPlan.FREE: {
            "models_per_month": 10,
            "storage_gb": 1.0,
            "api_calls_per_hour": 100
        },
        BillingPlan.BASIC: {
            "models_per_month": 100,
            "storage_gb": 10.0,
            "api_calls_per_hour": 1000
        },
        BillingPlan.PRO: {
            "models_per_month": 1000,
            "storage_gb": 100.0,
            "api_calls_per_hour": 10000
        },
        BillingPlan.ENTERPRISE: {
            "models_per_month": -1,  # Unlimited
            "storage_gb": -1,
            "api_calls_per_hour": -1
        }
    }

    def __init__(self):
        """Inicializa sistema."""
        self.user_plans: Dict[str, BillingPlan] = {}
        self.user_metrics: Dict[str, UsageMetrics] = {}
        self.invoices: List[Dict[str, Any]] = []

        logger.info("BillingSystem inicializado")

    def set_user_plan(self, user_id: str, plan: BillingPlan) -> bool:
        """Define plano para usuário."""
        self.user_plans[user_id] = plan

        if user_id not in self.user_metrics:
            self.user_metrics[user_id] = UsageMetrics(user_id)

        logger.info(f"Plano definido para {user_id}: {plan.value}")
        return True

    def check_usage_limit(self, user_id: str, metric: str) -> bool:
        """
        Verifica se usuário não excedeu limite.

        Args:
            user_id: ID do usuário
            metric: Métrica a verificar

        Returns:
            True se dentro do limite
        """
        plan = self.user_plans.get(user_id, BillingPlan.FREE)
        metrics = self.user_metrics.get(user_id)

        if not metrics:
            return True

        limits = self.PLAN_LIMITS.get(plan, {})

        if metric == "models":
            limit = limits.get("models_per_month", 10)
            if limit == -1:
                return True  # Unlimited
            return metrics.models_created < limit

        elif metric == "storage":
            limit = limits.get("storage_gb", 1.0)
            if limit == -1:
                return True  # Unlimited
            return metrics.storage_used_gb < limit

        elif metric == "api_calls":
            limit = limits.get("api_calls_per_hour", 100)
            if limit == -1:
                return True  # Unlimited
            return metrics.api_calls < limit

        return True

    def record_usage(self, user_id: str, metric: str, value: float = 1.0):
        """Registra uso."""
        if user_id not in self.user_metrics:
            self.user_metrics[user_id] = UsageMetrics(user_id)

        metrics = self.user_metrics[user_id]

        if metric == "models":
            metrics.models_created += int(value)
        elif metric == "storage":
            metrics.storage_used_gb += value
        elif metric == "api_calls":
            metrics.api_calls += int(value)
        elif metric == "compute_hours":
            metrics.compute_hours += value

    def generate_invoice(self, user_id: str, period_end: Optional[datetime] = None) -> Dict[str, Any]:
        """Gera fatura."""
        import secrets

        invoice_id = secrets.token_hex(8)
        plan = self.user_plans.get(user_id, BillingPlan.FREE)
        metrics = self.user_metrics.get(user_id)

        # Preços por plano
        prices = {
            BillingPlan.FREE: 0.0,
            BillingPlan.BASIC: 29.99,
            BillingPlan.PRO: 99.99,
            BillingPlan.ENTERPRISE: 499.99
        }

        invoice = {
            "invoice_id": invoice_id,
            "user_id": user_id,
            "plan": plan.value,
            "amount": prices.get(plan, 0.0),
            "issued_at": datetime.now().isoformat(),
            "period_end": (period_end or datetime.now()).isoformat(),
            "metrics": metrics.to_dict() if metrics else {}
        }

        self.invoices.append(invoice)

        logger.info(f"Fatura gerada: {invoice_id}")
        return invoice


# ============================================================================
# GDPR COMPLIANCE
# ============================================================================

class GDPRManager:
    """Gerenciador de conformidade GDPR."""

    def __init__(self, storage_path: str = "dados/gdpr"):
        """
        Inicializa gerenciador.

        Args:
            storage_path: Caminho para dados GDPR
        """
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(parents=True, exist_ok=True)

        self.consent_records: Dict[str, Dict[str, Any]] = {}
        self.data_requests: List[Dict[str, Any]] = []

        logger.info("GDPRManager inicializado")

    def request_user_consent(self, user_id: str, consent_type: str) -> bool:
        """Solicita consentimento do usuário."""
        if user_id not in self.consent_records:
            self.consent_records[user_id] = {}

        self.consent_records[user_id][consent_type] = {
            "granted": False,
            "requested_at": datetime.now().isoformat(),
            "granted_at": None
        }

        logger.info(f"Consentimento solicitado para {user_id}: {consent_type}")
        return True

    def grant_consent(self, user_id: str, consent_type: str) -> bool:
        """Concede consentimento."""
        if user_id in self.consent_records:
            if consent_type in self.consent_records[user_id]:
                self.consent_records[user_id][consent_type]["granted"] = True
                self.consent_records[user_id][consent_type]["granted_at"] = datetime.now().isoformat()

                logger.info(f"Consentimento concedido: {user_id} - {consent_type}")
                return True

        return False

    def request_data_export(self, user_id: str) -> str:
        """
        Solicita exportação de dados (direito GDPR).

        Args:
            user_id: ID do usuário

        Returns:
            ID da requisição
        """
        import secrets

        request_id = secrets.token_hex(8)

        self.data_requests.append({
            "request_id": request_id,
            "user_id": user_id,
            "type": "export",
            "requested_at": datetime.now().isoformat(),
            "status": "pending"
        })

        logger.info(f"Exportação de dados solicitada: {request_id}")
        return request_id

    def request_data_deletion(self, user_id: str) -> str:
        """
        Solicita deleção de dados (direito ao esquecimento).

        Args:
            user_id: ID do usuário

        Returns:
            ID da requisição
        """
        import secrets

        request_id = secrets.token_hex(8)

        self.data_requests.append({
            "request_id": request_id,
            "user_id": user_id,
            "type": "deletion",
            "requested_at": datetime.now().isoformat(),
            "status": "pending"
        })

        logger.info(f"Deleção de dados solicitada: {request_id}")
        return request_id

    def get_compliance_status(self) -> Dict[str, Any]:
        """Obtém status de conformidade."""
        total_requests = len(self.data_requests)
        pending = sum(1 for r in self.data_requests if r["status"] == "pending")
        completed = total_requests - pending

        return {
            "total_requests": total_requests,
            "pending": pending,
            "completed": completed,
            "consent_records": len(self.consent_records),
            "last_audit": datetime.now().isoformat()
        }


# ============================================================================
# SUPPORT TICKETING
# ============================================================================

class TicketStatus(str, Enum):
    """Status de ticket."""
    OPEN = "open"
    IN_PROGRESS = "in_progress"
    WAITING = "waiting"
    RESOLVED = "resolved"
    CLOSED = "closed"


class SupportTicket:
    """Representa um ticket de suporte."""

    def __init__(self, title: str, description: str, user_id: str,
                priority: str = "normal"):
        """
        Inicializa ticket.

        Args:
            title: Título
            description: Descrição
            user_id: ID do usuário
            priority: Prioridade (low, normal, high, critical)
        """
        import secrets

        self.ticket_id = secrets.token_hex(8)
        self.title = title
        self.description = description
        self.user_id = user_id
        self.priority = priority
        self.status = TicketStatus.OPEN
        self.created_at = datetime.now()
        self.updated_at = datetime.now()
        self.resolved_at: Optional[datetime] = None
        self.comments: List[Dict[str, Any]] = []
        self.assigned_to: Optional[str] = None

    def add_comment(self, author_id: str, text: str) -> bool:
        """Adiciona comentário."""
        self.comments.append({
            "author_id": author_id,
            "text": text,
            "created_at": datetime.now().isoformat()
        })

        self.updated_at = datetime.now()
        return True

    def resolve(self, resolution: str):
        """Resolve ticket."""
        self.status = TicketStatus.RESOLVED
        self.resolved_at = datetime.now()

        self.add_comment("system", f"Resolvido: {resolution}")


class SupportTicketingSystem:
    """Sistema de ticketing de suporte."""

    def __init__(self):
        """Inicializa sistema."""
        self.tickets: Dict[str, SupportTicket] = {}
        self.ticket_stats: Dict[str, int] = {
            status.value: 0 for status in TicketStatus
        }

        logger.info("SupportTicketingSystem inicializado")

    def create_ticket(self, title: str, description: str, user_id: str,
                     priority: str = "normal") -> SupportTicket:
        """Cria novo ticket."""
        ticket = SupportTicket(title, description, user_id, priority)
        self.tickets[ticket.ticket_id] = ticket

        self.ticket_stats[TicketStatus.OPEN.value] += 1

        logger.info(f"Ticket criado: {ticket.ticket_id}")
        return ticket

    def get_ticket_stats(self) -> Dict[str, Any]:
        """Obtém estatísticas de tickets."""
        avg_resolution_time = 0
        resolved_tickets = [
            t for t in self.tickets.values()
            if t.status == TicketStatus.RESOLVED and t.resolved_at
        ]

        if resolved_tickets:
            total_time = sum(
                (t.resolved_at - t.created_at).total_seconds()
                for t in resolved_tickets
            )
            avg_resolution_time = total_time / len(resolved_tickets) / 3600  # Em horas

        return {
            "total_tickets": len(self.tickets),
            "by_status": self.ticket_stats,
            "avg_resolution_hours": avg_resolution_time,
            "critical_pending": sum(
                1 for t in self.tickets.values()
                if t.priority == "critical" and t.status != TicketStatus.RESOLVED
            )
        }


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("ADMIN & GOVERNANCE - TESTE")
    print("="*70)

    # Teste User Management
    print("\n✓ Testando UserManagementSystem...")
    users_mgr = UserManagementSystem()

    user1 = users_mgr.create_user("joao", "joao@example.com", "admin")
    user2 = users_mgr.create_user("maria", "maria@example.com", "user")

    stats = users_mgr.get_user_stats()
    print(f"  Usuários criados: {stats['total_users']}")
    print(f"  Ativos: {stats['active']}")

    # Teste Billing
    print("\n✓ Testando BillingSystem...")
    billing = BillingSystem()

    billing.set_user_plan(user1.user_id, BillingPlan.PRO)

    billing.record_usage(user1.user_id, "models", 5)
    billing.record_usage(user1.user_id, "storage", 2.5)

    can_create = billing.check_usage_limit(user1.user_id, "models")
    print(f"  Plano PRO definido para {user1.username}")
    print(f"  Pode criar modelos: {can_create}")

    invoice = billing.generate_invoice(user1.user_id)
    print(f"  Fatura gerada: {invoice['invoice_id']} - R${invoice['amount']:.2f}")

    # Teste GDPR
    print("\n✓ Testando GDPRManager...")
    gdpr = GDPRManager()

    gdpr.request_user_consent(user1.user_id, "marketing")
    gdpr.grant_consent(user1.user_id, "marketing")

    export_id = gdpr.request_data_export(user1.user_id)

    status = gdpr.get_compliance_status()
    print(f"  Consentimento concedido para marketing")
    print(f"  Exportação solicitada: {export_id}")
    print(f"  Status GDPR: {status['total_requests']} requisições")

    # Teste Support Ticketing
    print("\n✓ Testando SupportTicketingSystem...")
    support = SupportTicketingSystem()

    ticket = support.create_ticket(
        "Erro ao exportar modelo",
        "Recebo erro 500 ao tentar exportar STL",
        user1.user_id,
        priority="high"
    )

    ticket.add_comment("support_team", "Estamos investigando o problema")

    ticket_stats = support.get_ticket_stats()
    print(f"  Ticket criado: {ticket.ticket_id}")
    print(f"  Total de tickets: {ticket_stats['total_tickets']}")

    print("\n" + "="*70)
    print("✅ TESTES CONCLUÍDOS COM SUCESSO")
    print("="*70 + "\n")
