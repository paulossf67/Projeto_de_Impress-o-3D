"""
Monitoramento & Observabilidade - Métricas, Tracing, APM, Alertas
Production-Ready Monitoring v4.0

Componentes:
- Métricas Prometheus
- Tracing distribuído (Jaeger-ready)
- APM dashboard
- Alertas inteligentes
- SLA tracking
- Performance dashboard
"""

import time
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable, Any
from enum import Enum
from pathlib import Path
import json
from functools import wraps
from collections import defaultdict, deque

logger = logging.getLogger(__name__)


# ============================================================================
# ENUMS
# ============================================================================

class MetricType(str, Enum):
    """Tipos de métricas."""
    COUNTER = "counter"       # Contador incrementável
    GAUGE = "gauge"           # Valor instantâneo
    HISTOGRAM = "histogram"   # Distribuição
    SUMMARY = "summary"       # Resumo


class AlertSeverity(str, Enum):
    """Níveis de severidade de alerta."""
    INFO = "info"
    WARNING = "warning"
    ERROR = "error"
    CRITICAL = "critical"


class MetricUnit(str, Enum):
    """Unidades de métrica."""
    SECONDS = "seconds"
    MILLISECONDS = "milliseconds"
    BYTES = "bytes"
    COUNT = "count"
    PERCENT = "percent"


# ============================================================================
# METRIC
# ============================================================================

class Metric:
    """Representa uma métrica."""

    def __init__(self, name: str, metric_type: MetricType, unit: MetricUnit,
                description: str = ""):
        """
        Inicializa métrica.

        Args:
            name: Nome da métrica
            metric_type: Tipo de métrica
            unit: Unidade
            description: Descrição
        """
        self.name = name
        self.metric_type = metric_type
        self.unit = unit
        self.description = description
        self.created_at = datetime.now()
        self.last_updated = datetime.now()

        # Dados por tipo
        if metric_type == MetricType.COUNTER:
            self.value = 0
        elif metric_type == MetricType.GAUGE:
            self.value = 0.0
        elif metric_type == MetricType.HISTOGRAM:
            self.values: List[float] = []
        elif metric_type == MetricType.SUMMARY:
            self.values: deque = deque(maxlen=1000)

    def increment(self, amount: float = 1):
        """Incrementa contador."""
        if self.metric_type == MetricType.COUNTER:
            self.value += amount
            self.last_updated = datetime.now()

    def set(self, value: float):
        """Define valor de gauge."""
        if self.metric_type == MetricType.GAUGE:
            self.value = value
            self.last_updated = datetime.now()

    def observe(self, value: float):
        """Registra observação (histogram/summary)."""
        if self.metric_type in [MetricType.HISTOGRAM, MetricType.SUMMARY]:
            self.values.append(value)
            self.last_updated = datetime.now()

    def get_value(self) -> Any:
        """Obtém valor da métrica."""
        if self.metric_type in [MetricType.COUNTER, MetricType.GAUGE]:
            return self.value
        elif self.metric_type == MetricType.HISTOGRAM:
            return {
                "count": len(self.values),
                "sum": sum(self.values),
                "min": min(self.values) if self.values else 0,
                "max": max(self.values) if self.values else 0,
            }
        elif self.metric_type == MetricType.SUMMARY:
            values = list(self.values)
            if not values:
                return {}

            sorted_values = sorted(values)
            return {
                "count": len(values),
                "sum": sum(values),
                "mean": sum(values) / len(values),
                "min": sorted_values[0],
                "max": sorted_values[-1],
                "p50": sorted_values[len(values) // 2],
                "p95": sorted_values[int(len(values) * 0.95)],
                "p99": sorted_values[int(len(values) * 0.99)],
            }


# ============================================================================
# PROMETHEUS METRICS REGISTRY
# ============================================================================

class MetricsRegistry:
    """Registro de métricas Prometheus-style."""

    def __init__(self):
        """Inicializa registry."""
        self.metrics: Dict[str, Metric] = {}
        logger.info("MetricsRegistry inicializado")

    def register(self, name: str, metric_type: MetricType, unit: MetricUnit,
                description: str = "") -> Metric:
        """
        Registra uma métrica.

        Args:
            name: Nome único
            metric_type: Tipo de métrica
            unit: Unidade
            description: Descrição

        Returns:
            Objeto Metric
        """
        if name in self.metrics:
            logger.warning(f"Métrica {name} já registrada")
            return self.metrics[name]

        metric = Metric(name, metric_type, unit, description)
        self.metrics[name] = metric

        logger.debug(f"Métrica registrada: {name}")
        return metric

    def get_metric(self, name: str) -> Optional[Metric]:
        """Obtém métrica registrada."""
        return self.metrics.get(name)

    def get_all_metrics(self) -> Dict[str, Any]:
        """Obtém todas as métricas."""
        return {
            name: {
                "value": metric.get_value(),
                "type": metric.metric_type.value,
                "unit": metric.unit.value,
                "description": metric.description,
                "last_updated": metric.last_updated.isoformat()
            }
            for name, metric in self.metrics.items()
        }

    def export_prometheus(self) -> str:
        """Exporta métricas em formato Prometheus."""
        lines = []

        for name, metric in self.metrics.items():
            # Adicionar help e type
            lines.append(f"# HELP {name} {metric.description}")
            lines.append(f"# TYPE {name} {metric.metric_type.value}")

            # Adicionar valor
            value = metric.get_value()
            if isinstance(value, dict):
                for key, val in value.items():
                    lines.append(f"{name}_{key} {val}")
            else:
                lines.append(f"{name} {value}")

            lines.append("")

        return "\n".join(lines)


# ============================================================================
# TRACE/SPAN
# ============================================================================

class Span:
    """Representa um span de rastreamento."""

    def __init__(self, trace_id: str, span_id: str, operation: str,
                parent_span_id: Optional[str] = None):
        """
        Inicializa span.

        Args:
            trace_id: ID do trace
            span_id: ID do span
            operation: Nome da operação
            parent_span_id: ID do span pai
        """
        self.trace_id = trace_id
        self.span_id = span_id
        self.operation = operation
        self.parent_span_id = parent_span_id
        self.start_time = datetime.now()
        self.end_time: Optional[datetime] = None
        self.duration: Optional[float] = None
        self.tags: Dict[str, Any] = {}
        self.logs: List[Dict[str, Any]] = []
        self.status = "pending"

    def set_tag(self, key: str, value: Any):
        """Adiciona tag ao span."""
        self.tags[key] = value

    def log_event(self, message: str, level: str = "info"):
        """Log de evento no span."""
        self.logs.append({
            "timestamp": datetime.now().isoformat(),
            "level": level,
            "message": message
        })

    def end(self, status: str = "success"):
        """Finaliza span."""
        self.end_time = datetime.now()
        self.duration = (self.end_time - self.start_time).total_seconds()
        self.status = status

    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário."""
        return {
            "trace_id": self.trace_id,
            "span_id": self.span_id,
            "parent_span_id": self.parent_span_id,
            "operation": self.operation,
            "start_time": self.start_time.isoformat(),
            "end_time": self.end_time.isoformat() if self.end_time else None,
            "duration_seconds": self.duration,
            "status": self.status,
            "tags": self.tags,
            "logs": self.logs
        }


# ============================================================================
# TRACE COLLECTOR
# ============================================================================

class TracingCollector:
    """Coletor de rastreamento distribuído (Jaeger-ready)."""

    def __init__(self, service_name: str = "impressao3d"):
        """
        Inicializa coletor.

        Args:
            service_name: Nome do serviço
        """
        self.service_name = service_name
        self.traces: Dict[str, List[Span]] = defaultdict(list)
        self.span_stack: List[Span] = []
        logger.info(f"TracingCollector inicializado para {service_name}")

    def start_span(self, operation: str, trace_id: Optional[str] = None) -> Span:
        """
        Inicia novo span.

        Args:
            operation: Nome da operação
            trace_id: ID do trace (gerado se não fornecido)

        Returns:
            Novo span
        """
        import secrets

        if trace_id is None:
            trace_id = secrets.token_hex(8)

        parent_span_id = self.span_stack[-1].span_id if self.span_stack else None
        span_id = secrets.token_hex(8)

        span = Span(trace_id, span_id, operation, parent_span_id)
        self.span_stack.append(span)
        self.traces[trace_id].append(span)

        logger.debug(f"Span iniciado: {operation} ({span_id})")

        return span

    def end_span(self, status: str = "success"):
        """Finaliza span atual."""
        if self.span_stack:
            span = self.span_stack.pop()
            span.end(status)
            logger.debug(f"Span finalizado: {span.operation} ({span.status})")

    def get_trace(self, trace_id: str) -> Optional[List[Span]]:
        """Obtém trace completo."""
        return self.traces.get(trace_id)

    def export_jaeger(self, trace_id: str) -> Optional[Dict[str, Any]]:
        """Exporta trace em formato Jaeger."""
        spans = self.get_trace(trace_id)
        if not spans:
            return None

        return {
            "traceID": trace_id,
            "spans": [span.to_dict() for span in spans],
            "processes": {
                "p1": {
                    "serviceName": self.service_name,
                    "tags": []
                }
            }
        }


# ============================================================================
# ALERT
# ============================================================================

class Alert:
    """Representa um alerta."""

    def __init__(self, name: str, metric_name: str, condition: Callable,
                severity: AlertSeverity, description: str = ""):
        """
        Inicializa alerta.

        Args:
            name: Nome do alerta
            metric_name: Métrica a monitorar
            condition: Função lambda que retorna True se alerta deve disparar
            severity: Severidade
            description: Descrição
        """
        self.name = name
        self.metric_name = metric_name
        self.condition = condition
        self.severity = severity
        self.description = description
        self.triggered = False
        self.triggered_at: Optional[datetime] = None
        self.trigger_count = 0


# ============================================================================
# ALERT MANAGER
# ============================================================================

class AlertManager:
    """Gerenciador de alertas."""

    def __init__(self, metrics_registry: MetricsRegistry):
        """
        Inicializa gerenciador.

        Args:
            metrics_registry: Registry de métricas
        """
        self.metrics = metrics_registry
        self.alerts: Dict[str, Alert] = {}
        self.triggered_alerts: List[Dict[str, Any]] = []
        logger.info("AlertManager inicializado")

    def register_alert(self, name: str, metric_name: str, condition: Callable,
                      severity: AlertSeverity, description: str = "") -> Alert:
        """
        Registra alerta.

        Args:
            name: Nome do alerta
            metric_name: Métrica a monitorar
            condition: Função lambda
            severity: Severidade
            description: Descrição

        Returns:
            Objeto Alert
        """
        alert = Alert(name, metric_name, condition, severity, description)
        self.alerts[name] = alert

        logger.info(f"Alerta registrado: {name}")
        return alert

    def check_alerts(self) -> List[Alert]:
        """
        Verifica todos os alertas.

        Returns:
            Lista de alertas disparados
        """
        triggered = []

        for alert in self.alerts.values():
            metric = self.metrics.get_metric(alert.metric_name)
            if not metric:
                continue

            value = metric.get_value()

            # Verificar condição
            try:
                if alert.condition(value):
                    if not alert.triggered:
                        alert.triggered = True
                        alert.triggered_at = datetime.now()
                        alert.trigger_count += 1

                        self.triggered_alerts.append({
                            "name": alert.name,
                            "severity": alert.severity.value,
                            "metric": alert.metric_name,
                            "value": value,
                            "timestamp": alert.triggered_at.isoformat(),
                            "description": alert.description
                        })

                        logger.warning(
                            f"ALERTA: {alert.name} ({alert.severity.value}) - {alert.description}"
                        )

                        triggered.append(alert)
                else:
                    if alert.triggered:
                        alert.triggered = False
                        logger.info(f"Alerta resolvido: {alert.name}")
            except Exception as e:
                logger.error(f"Erro ao verificar alerta {alert.name}: {e}")

        return triggered


# ============================================================================
# SLA TRACKER
# ============================================================================

class SLATracker:
    """Rastreador de SLA (Service Level Agreement)."""

    def __init__(self, service_name: str):
        """
        Inicializa SLA tracker.

        Args:
            service_name: Nome do serviço
        """
        self.service_name = service_name
        self.start_time = datetime.now()
        self.incidents: List[Dict[str, Any]] = []
        self.uptime_hours = 0.0
        self.downtime_hours = 0.0

    def record_incident(self, duration_seconds: float, severity: AlertSeverity,
                       description: str):
        """
        Registra incident.

        Args:
            duration_seconds: Duração do incident
            severity: Severidade
            description: Descrição
        """
        self.incidents.append({
            "timestamp": datetime.now().isoformat(),
            "duration_seconds": duration_seconds,
            "severity": severity.value,
            "description": description
        })

        downtime_hours = duration_seconds / 3600
        self.downtime_hours += downtime_hours

        logger.error(f"Incident registrado: {description} ({downtime_hours:.2f}h de downtime)")

    def get_uptime_percentage(self) -> float:
        """
        Calcula percentual de uptime.

        Returns:
            Percentual (0-100)
        """
        total_hours = (datetime.now() - self.start_time).total_seconds() / 3600

        if total_hours == 0:
            return 100.0

        uptime = (1 - self.downtime_hours / total_hours) * 100
        return max(0, min(100, uptime))

    def get_sla_status(self, target_percentage: float = 99.9) -> Dict[str, Any]:
        """
        Obtém status de SLA.

        Args:
            target_percentage: Percentual alvo (padrão: 99.9%)

        Returns:
            Status de SLA
        """
        current_uptime = self.get_uptime_percentage()

        return {
            "service": self.service_name,
            "target_uptime": target_percentage,
            "current_uptime": current_uptime,
            "is_compliant": current_uptime >= target_percentage,
            "incidents": len(self.incidents),
            "total_downtime_hours": self.downtime_hours,
            "uptime_since": self.start_time.isoformat()
        }


# ============================================================================
# PERFORMANCE DASHBOARD
# ============================================================================

class PerformanceDashboard:
    """Dashboard de performance."""

    def __init__(self, metrics_registry: MetricsRegistry):
        """
        Inicializa dashboard.

        Args:
            metrics_registry: Registry de métricas
        """
        self.metrics = metrics_registry
        self.snapshots: deque = deque(maxlen=288)  # 24 horas com snapshots a cada 5 min

    def take_snapshot(self) -> Dict[str, Any]:
        """Tira snapshot do estado atual."""
        snapshot = {
            "timestamp": datetime.now().isoformat(),
            "metrics": self.metrics.get_all_metrics()
        }

        self.snapshots.append(snapshot)
        return snapshot

    def get_trends(self, metric_name: str, periods: int = 10) -> Dict[str, Any]:
        """
        Obtém tendências de métrica.

        Args:
            metric_name: Nome da métrica
            periods: Número de períodos

        Returns:
            Dados de tendência
        """
        values = []
        timestamps = []

        for snapshot in list(self.snapshots)[-periods:]:
            if metric_name in snapshot["metrics"]:
                value = snapshot["metrics"][metric_name]["value"]
                if isinstance(value, (int, float)):
                    values.append(value)
                    timestamps.append(snapshot["timestamp"])

        if not values:
            return {}

        return {
            "metric": metric_name,
            "values": values,
            "timestamps": timestamps,
            "avg": sum(values) / len(values),
            "min": min(values),
            "max": max(values),
            "trend": "up" if values[-1] > values[0] else "down"
        }


# ============================================================================
# TESTE
# ============================================================================

if __name__ == "__main__":
    print("\n" + "="*70)
    print("MONITORAMENTO & OBSERVABILIDADE - TESTE")
    print("="*70)

    # Teste Metrics
    print("\n✓ Testando MetricsRegistry...")
    registry = MetricsRegistry()

    response_time = registry.register(
        "api_response_time_ms",
        MetricType.HISTOGRAM,
        MetricUnit.MILLISECONDS,
        "Tempo de resposta de API"
    )

    for _ in range(100):
        response_time.observe(50 + (_ % 30))

    metrics = registry.get_all_metrics()
    print(f"  Métrica registrada: {response_time.name}")
    print(f"  Valor: {response_time.get_value()}")

    # Teste Tracing
    print("\n✓ Testando TracingCollector...")
    tracer = TracingCollector("api-service")

    trace_id = "trace-123"
    span1 = tracer.start_span("request_handler", trace_id)
    span1.set_tag("user_id", "user123")
    span1.set_tag("path", "/api/models")

    span2 = tracer.start_span("db_query", trace_id)
    span2.log_event("Executando query")
    tracer.end_span()

    tracer.end_span()

    trace = tracer.get_trace(trace_id)
    print(f"  Trace criado com {len(trace) if trace else 0} spans")

    # Teste Alertas
    print("\n✓ Testando AlertManager...")
    alert_mgr = AlertManager(registry)

    alert = alert_mgr.register_alert(
        "high_response_time",
        "api_response_time_ms",
        lambda val: val.get("max", 0) > 200,
        AlertSeverity.WARNING,
        "Tempo de resposta acima de 200ms"
    )

    triggered = alert_mgr.check_alerts()
    print(f"  Alerta registrado: {alert.name}")
    print(f"  Alertas disparados: {len(triggered)}")

    # Teste SLA
    print("\n✓ Testando SLATracker...")
    sla = SLATracker("api-service")

    sla.record_incident(300, AlertSeverity.ERROR, "Falha no banco de dados")
    sla.record_incident(60, AlertSeverity.WARNING, "Pico de latência")

    sla_status = sla.get_sla_status(99.9)
    print(f"  SLA Target: {sla_status['target_uptime']}%")
    print(f"  Current Uptime: {sla_status['current_uptime']:.2f}%")
    print(f"  Compliant: {sla_status['is_compliant']}")

    # Teste Dashboard
    print("\n✓ Testando PerformanceDashboard...")
    dashboard = PerformanceDashboard(registry)

    for i in range(5):
        dashboard.take_snapshot()
        time.sleep(0.1)

    snapshot = dashboard.take_snapshot()
    print(f"  Snapshots coletados: {len(dashboard.snapshots)}")

    print("\n" + "="*70)
    print("✅ TESTES CONCLUÍDOS COM SUCESSO")
    print("="*70 + "\n")
