#!/usr/bin/env python3
"""
Sistema Impressão 3D v4.0 - Health Checks Avançados
Verifica saúde completa do sistema em produção

Uso:
    python health_check_advanced.py                    # Check local
    python health_check_advanced.py --url https://...  # Check produção
"""

import sys
import json
import time
import httpx
import asyncio
from typing import Dict, List, Tuple
from datetime import datetime
import argparse


class HealthChecker:
    """Verifica saúde completa do sistema."""

    COLORS = {
        "GREEN": "\033[92m",
        "RED": "\033[91m",
        "YELLOW": "\033[93m",
        "BLUE": "\033[94m",
        "RESET": "\033[0m",
        "BOLD": "\033[1m",
    }

    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")
        self.results: Dict[str, any] = {}
        self.start_time = time.time()

    def colored(self, text: str, color: str) -> str:
        """Retorna texto colorido."""
        return f"{self.COLORS[color]}{text}{self.COLORS['RESET']}"

    def print_header(self, title: str) -> None:
        """Imprime cabeçalho."""
        print(f"\n{self.colored(f'╔═══════════════════════════════════════╗', 'BLUE')}")
        print(f"{self.colored(f'║ {title:^37} ║', 'BLUE')}")
        print(f"{self.colored(f'╚═══════════════════════════════════════╝', 'BLUE')}\n")

    async def check_endpoint(
        self, path: str, method: str = "GET", expected_status: int = 200
    ) -> Tuple[bool, str, int]:
        """Verifica um endpoint."""
        try:
            url = f"{self.base_url}{path}"
            async with httpx.AsyncClient(timeout=10) as client:
                if method == "GET":
                    response = await client.get(url)
                elif method == "POST":
                    response = await client.post(url, json={})
                else:
                    return False, "Método não suportado", 0

            success = response.status_code == expected_status
            return success, response.text[:100], response.status_code
        except Exception as e:
            return False, str(e), 0

    async def run_all_checks(self) -> None:
        """Executa todos os checks."""
        self.print_header("🔍 HEALTH CHECKS AVANÇADOS")

        print(f"🌐 URL: {self.colored(self.base_url, 'BOLD')}\n")

        # 1. LIVENESS
        print(f"{self.colored('1️⃣  LIVENESS', 'BOLD')} (API viva?)")
        success, msg, status = await self.check_endpoint("/health/live")
        if success:
            print(f"   {self.colored('✅ PASSOU', 'GREEN')} - API está viva (HTTP {status})")
        else:
            print(f"   {self.colored('❌ FALHOU', 'RED')} - API não respondeu ({msg})")
        self.results["liveness"] = success

        # 2. READINESS
        print(f"\n{self.colored('2️⃣  READINESS', 'BOLD')} (API pronta?)")
        success, msg, status = await self.check_endpoint("/health/ready")
        if success:
            print(f"   {self.colored('✅ PASSOU', 'GREEN')} - API pronta (HTTP {status})")
        else:
            print(f"   {self.colored('❌ FALHOU', 'RED')} - API não pronta ({msg})")
        self.results["readiness"] = success

        # 3. HEALTH DETALHADO
        print(f"\n{self.colored('3️⃣  HEALTH DETALHADO', 'BOLD')} (Componentes?)")
        success, msg, status = await self.check_endpoint("/health")
        if success:
            print(f"   {self.colored('✅ PASSOU', 'GREEN')} - Componentes OK")
            try:
                data = json.loads(msg)
                for key, value in data.items():
                    status_icon = "✅" if value.get("healthy", True) else "❌"
                    print(f"      {status_icon} {key}: {value.get('status', 'unknown')}")
            except:
                pass
        else:
            print(f"   {self.colored('❌ FALHOU', 'RED')} - Não foi possível obter detalhes")
        self.results["health"] = success

        # 4. API INFO
        print(f"\n{self.colored('4️⃣  INFORMAÇÕES DA API', 'BOLD')} (Versão?)")
        success, msg, status = await self.check_endpoint("/api/system/info")
        if success:
            print(f"   {self.colored('✅ PASSOU', 'GREEN')} - Sistema respondendo")
            try:
                data = json.loads(msg)
                print(f"      Versão: {data.get('versao', 'N/A')}")
                print(f"      Status: {data.get('status', 'N/A')}")
                print(f"      Endpoints: {data.get('endpoints', 'N/A')}")
            except:
                pass
        else:
            print(f"   {self.colored('❌ FALHOU', 'RED')} - Endpoint não disponível")
        self.results["api_info"] = success

        # 5. DOCS
        print(f"\n{self.colored('5️⃣  DOCUMENTAÇÃO', 'BOLD')} (OpenAPI/Swagger?)")
        success, msg, status = await self.check_endpoint("/api/docs", expected_status=200)
        if success:
            print(f"   {self.colored('✅ PASSOU', 'GREEN')} - Swagger UI acessível")
            print(f"      📚 Acesse: {self.base_url}/api/docs")
        else:
            print(f"   {self.colored('⚠️  AVISO', 'YELLOW')} - Swagger pode estar desabilitado")
        self.results["docs"] = success

        # 6. METRICS
        print(f"\n{self.colored('6️⃣  MÉTRICAS PROMETHEUS', 'BOLD')} (Monitoramento?)")
        success, msg, status = await self.check_endpoint("/metrics")
        if success:
            print(f"   {self.colored('✅ PASSOU', 'GREEN')} - Métricas disponíveis")
            print(f"      📊 Acesse: {self.base_url}/metrics")
        else:
            print(f"   {self.colored('⚠️  AVISO', 'YELLOW')} - Métricas não disponíveis")
        self.results["metrics"] = success

        # 7. DATABASE
        print(f"\n{self.colored('7️⃣  DATABASE', 'BOLD')} (PostgreSQL conectado?)")
        # Este é um check teórico - você implementaria no seu endpoint
        print(f"   ℹ️  Verificar no dashboard de produção (Render/Railway)")

        # 8. CACHE
        print(f"\n{self.colored('8️⃣  CACHE', 'BOLD')} (Redis conectado?)")
        print(f"   ℹ️  Verificar no dashboard de produção (Render/Railway)")

        # Resumo
        self.print_summary()

    def print_summary(self) -> None:
        """Imprime resumo dos checks."""
        self.print_header("📊 RESUMO DOS TESTES")

        passed = sum(1 for v in self.results.values() if v)
        total = len(self.results)

        print(f"Testes executados: {passed}/{total}")
        print()

        for check, result in self.results.items():
            status = self.colored("✅ PASSOU", "GREEN") if result else self.colored("❌ FALHOU", "RED")
            print(f"  {status} - {check.replace('_', ' ').title()}")

        print()

        if passed == total:
            print(self.colored("🎉 TODOS OS TESTES PASSARAM!", "GREEN"))
            print(self.colored("Sistema está 100% pronto para produção! 🚀", "GREEN"))
        elif passed >= total * 0.8:
            print(self.colored("⚠️  ALGUNS TESTES FALHARAM", "YELLOW"))
            print(self.colored("Revise os erros acima", "YELLOW"))
        else:
            print(self.colored("❌ MÚLTIPLAS FALHAS DETECTADAS", "RED"))
            print(self.colored("Sistema não está pronto para produção", "RED"))

        elapsed = time.time() - self.start_time
        print(f"\n⏱️  Tempo total: {elapsed:.2f}s")
        print(f"📅 Data: {datetime.now().isoformat()}\n")

    async def run(self) -> None:
        """Executa todos os checks."""
        try:
            await self.run_all_checks()
        except KeyboardInterrupt:
            print(f"\n\n{self.colored('⚠️  Interrompido pelo usuário', 'YELLOW')}\n")
            sys.exit(0)
        except Exception as e:
            print(f"\n{self.colored(f'❌ Erro: {e}', 'RED')}\n")
            sys.exit(1)


async def main():
    parser = argparse.ArgumentParser(description="Health Checks Avançados")
    parser.add_argument(
        "--url",
        default="http://localhost:8000",
        help="URL base da API (default: http://localhost:8000)"
    )

    args = parser.parse_args()

    checker = HealthChecker(args.url)
    await checker.run()


if __name__ == "__main__":
    asyncio.run(main())
