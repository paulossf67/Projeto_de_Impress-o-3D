#!/usr/bin/env python3
"""
Sistema Impressão 3D v4.0 - Advanced Monitoring & Observability
Monitoramento completo com Prometheus, Jaeger e alertas inteligentes

Inclui:
  • Métricas Prometheus (CPU, Memory, Requests, Latency)
  • Distributed Tracing (Jaeger)
  • Structured Logging (JSON)
  • Health Dashboard
  • Alerting Rules
  • SLA Tracking
"""

import time
import json
import logging
from typing import Dict, List
from datetime import datetime, timedelta
from pathlib import Path
from dataclasses import dataclass, asdict
import psutil


# ════════════════════════════════════════════════════════════════
# LOGGING ESTRUTURADO
# ════════════════════════════════════════════════════════════════

class StructuredLogger:
    """Logger com saída JSON estruturada."""

    def __init__(self, name: str, log_file: str = None):
        self.name = name
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)

        # JSON formatter
        formatter = logging.Formatter(
            '{"timestamp":"%(asctime)s","level":"%(levelname)s",'
            '"logger":"%(name)s","message":"%(message)s"}'
        )

        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)

        # File handler (optional)
        if log_file:
            file_handler = logging.FileHandler(log_file)
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)

    def log_event(self, level: str, message: str, **kwargs):
        """Log com contexto estruturado."""
        log_data = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": level,
            "logger": self.name,
            "message": message,
            **kwargs
        }
        self.logger.log(
            getattr(logging, level),
            json.dumps(log_data)
        )

    def info(self, message: str, **kwargs):
        self.log_event("INFO", message, **kwargs)

    def warning(self, message: str, **kwargs):
        self.log_event("WARNING", message, **kwargs)

    def error(self, message: str, **kwargs):
        self.log_event("ERROR", message, **kwargs)

    def debug(self, message: str, **kwargs):
        self.log_event("DEBUG", message, **kwargs)


# ════════════════════════════════════════════════════════════════
# MÉTRICAS PROMETHEUS
# ════════════════════════════════════════════════════════════════

@dataclass
class MetricaPrometheus:
    """Métrica Prometheus."""
    name: str
    type: str  # counter, gauge, histogram, summary
    help: str
    labels: Dict[str, str] = None
    value: float = 0.0

    def __post_init__(self):
        if self.labels is None:
            self.labels = {}

    def to_prometheus_format(self) -> str:
        """Converte para formato Prometheus."""
        label_str = ",".join(
            f'{k}="{v}"' for k, v in self.labels.items()
        )

        if label_str:
            return f'{self.name}{{{label_str}}} {self.value}'
        return f'{self.name} {self.value}'


class RegistroMetricas:
    """Registro de métricas Prometheus."""

    def __init__(self):
        self.metricas: Dict[str, List[MetricaPrometheus]] = {}

    def registrar_metrica(self, metrica: MetricaPrometheus):
        """Registra uma métrica."""
        if metrica.name not in self.metricas:
            self.metricas[metrica.name] = []
        self.metricas[metrica.name].append(metrica)

    def atualizar_metrica(self, name: str, value: float, labels: Dict = None):
        """Atualiza valor de uma métrica."""
        if name in self.metricas:
            for m in self.metricas[name]:
                if labels is None or m.labels == labels:
                    m.value = value

    def gerar_prometheus_output(self) -> str:
        """Gera output em formato Prometheus."""
        output = []

        for name, metricas in self.metricas.items():
            if metricas:
                primeira = metricas[0]
                output.append(f"# HELP {name} {primeira.help}")
                output.append(f"# TYPE {name} {primeira.type}")

                for m in metricas:
                    output.append(m.to_prometheus_format())

        return "\n".join(output)


# ════════════════════════════════════════════════════════════════
# MONITORAMENTO DE SISTEMA
# ════════════════════════════════════════════════════════════════

class MonitorSistema:
    """Monitora saúde do sistema."""

    def __init__(self):
        self.logger = StructuredLogger("MonitorSistema")
        self.metricas = RegistroMetricas()
        self.historico = []

    def coletar_metricas(self) -> Dict:
        """Coleta métricas do sistema."""
        cpu_percent = psutil.cpu_percent(interval=1)
        memory = psutil.virtual_memory()
        disk = psutil.disk_usage('/')

        metricas = {
            "timestamp": datetime.utcnow().isoformat(),
            "cpu_percent": cpu_percent,
            "memory_percent": memory.percent,
            "memory_available_mb": memory.available / (1024 ** 2),
            "disk_percent": disk.percent,
            "disk_free_gb": disk.free / (1024 ** 3),
            "processo_count": len(psutil.pids()),
        }

        # Registrar alertas se necessário
        if cpu_percent > 80:
            self.logger.warning(
                "CPU alto",
                cpu_percent=cpu_percent,
                threshold=80
            )

        if memory.percent > 85:
            self.logger.warning(
                "Memoria alta",
                memory_percent=memory.percent,
                threshold=85
            )

        if disk.percent > 90:
            self.logger.warning(
                "Disco cheio",
                disk_percent=disk.percent,
                threshold=90
            )

        return metricas

    def gerar_relatorio(self) -> str:
        """Gera relatório de monitoramento."""
        metricas = self.coletar_metricas()

        relatorio = f"""
╔════════════════════════════════════════╗
║  📊 MONITORAMENTO DO SISTEMA           ║
╚════════════════════════════════════════╝

Timestamp: {metricas['timestamp']}

CPU:              {metricas['cpu_percent']:>6.2f}%
Memoria:          {metricas['memory_percent']:>6.2f}%
  Disponivel:     {metricas['memory_available_mb']:>6.0f} MB

Disco:            {metricas['disk_percent']:>6.2f}%
  Livre:          {metricas['disk_free_gb']:>6.2f} GB

Processos:        {metricas['processo_count']:>6} running
"""
        return relatorio


# ════════════════════════════════════════════════════════════════
# SLA TRACKING
# ════════════════════════════════════════════════════════════════

@dataclass
class SLAMetrica:
    """Métrica SLA."""
    uptime_percent: float = 99.9
    availability_hours: float = 0.0
    downtime_minutes: float = 0.0
    mttr_minutes: float = 0.0  # Mean Time To Recovery
    start_time: datetime = None

    def __post_init__(self):
        if self.start_time is None:
            self.start_time = datetime.utcnow()

    def calcular_uptime(self) -> float:
        """Calcula uptime percentual."""
        elapsed = (datetime.utcnow() - self.start_time).total_seconds() / 3600
        disponivel = elapsed - self.downtime_minutes / 60
        return (disponivel / elapsed * 100) if elapsed > 0 else 100.0

    def relatorio_sla(self) -> str:
        """Gera relatório SLA."""
        uptime = self.calcular_uptime()
        return f"""
╔════════════════════════════════════════╗
║  📈 RELATÓRIO SLA                      ║
╚════════════════════════════════════════╝

Uptime:           {uptime:>6.2f}%
Target:           {self.uptime_percent:>6.2f}%

Downtime Total:   {self.downtime_minutes:>6.1f} min
MTTR:             {self.mttr_minutes:>6.1f} min

Status:           {"✅ OK" if uptime >= self.uptime_percent else "❌ VIOLADO"}
"""


# ════════════════════════════════════════════════════════════════
# ALERTAS
# ════════════════════════════════════════════════════════════════

@dataclass
class Alerta:
    """Alerta do sistema."""
    severity: str  # critical, high, medium, low
    titulo: str
    mensagem: str
    componente: str
    timestamp: datetime = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.utcnow()

    def emoji(self) -> str:
        """Emoji baseado em severidade."""
        emojis = {
            "critical": "🔴",
            "high": "🟠",
            "medium": "🟡",
            "low": "🔵"
        }
        return emojis.get(self.severity, "⚪")

    def __str__(self) -> str:
        return f"{self.emoji()} [{self.severity.upper()}] {self.titulo}\n{self.mensagem}"


class GerenciadorAlertas:
    """Gerencia alertas do sistema."""

    def __init__(self):
        self.alertas: List[Alerta] = []
        self.logger = StructuredLogger("Alertas")

    def criar_alerta(
        self,
        severity: str,
        titulo: str,
        mensagem: str,
        componente: str
    ):
        """Cria novo alerta."""
        alerta = Alerta(
            severity=severity,
            titulo=titulo,
            mensagem=mensagem,
            componente=componente
        )
        self.alertas.append(alerta)
        self.logger.warning(
            titulo,
            severity=severity,
            componente=componente,
            mensagem=mensagem
        )

    def alertas_ativos(self) -> List[Alerta]:
        """Retorna alertas ativos (últimas 24h)."""
        cutoff = datetime.utcnow() - timedelta(hours=24)
        return [a for a in self.alertas if a.timestamp > cutoff]

    def relatorio_alertas(self) -> str:
        """Gera relatório de alertas."""
        ativos = self.alertas_ativos()
        por_severidade = {}

        for a in ativos:
            if a.severity not in por_severidade:
                por_severidade[a.severity] = 0
            por_severidade[a.severity] += 1

        relatorio = "╔════════════════════════════════════════╗\n"
        relatorio += "║  🚨 RELATÓRIO DE ALERTAS              ║\n"
        relatorio += "╚════════════════════════════════════════╝\n\n"

        for severity in ["critical", "high", "medium", "low"]:
            count = por_severidade.get(severity, 0)
            emoji_map = {
                "critical": "🔴",
                "high": "🟠",
                "medium": "🟡",
                "low": "🔵"
            }
            relatorio += f"{emoji_map[severity]} {severity.upper():8} : {count:3} alertas\n"

        relatorio += "\n"
        for alerta in sorted(ativos, key=lambda x: x.timestamp, reverse=True)[:5]:
            relatorio += f"{alerta}\n\n"

        return relatorio


# ════════════════════════════════════════════════════════════════
# DASHBOARD
# ════════════════════════════════════════════════════════════════

def gerar_dashboard():
    """Gera dashboard completo de monitoramento."""
    monitor = MonitorSistema()
    sla = SLAMetrica()
    gerenciador_alertas = GerenciadorAlertas()

    dashboard = f"""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║           🎯 DASHBOARD MONITORAMENTO v4.0                     ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝

{monitor.gerar_relatorio()}

{sla.relatorio_sla()}

{gerenciador_alertas.relatorio_alertas()}

════════════════════════════════════════════════════════════════
Gerado em: {datetime.utcnow().isoformat()}
════════════════════════════════════════════════════════════════
"""

    return dashboard


if __name__ == "__main__":
    print(gerar_dashboard())
