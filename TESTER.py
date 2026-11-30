# -*- coding: utf-8 -*-
"""
Teste Rápido - Sistema Impressao 3D v4.0
========================================
Verifica se todos os módulos estão funcionando.
"""

import sys
import os

# Fix encoding
os.environ['PYTHONIOENCODING'] = 'utf-8'
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

def test_imports():
    """Testa se todos os módulos podem ser importados."""
    print("\n" + "="*60)
    print("[TESTE] VERIFICANDO IMPORTS")
    print("="*60)
    
    modules = [
        ("geometria.engrenagens", "Engrenagem"),
        ("geometria.texto", "Texto3D"),
        ("malha.manipulacao", "ManipuladorMalha"),
        ("autenticacao", "GerenciadorAutenticacao"),
        ("config", "config"),
        ("logging_config", "logger_app"),
        ("health_checks", "HealthCheckManager"),
        ("email_notifications", "NotificationManager"),
        ("search_filter", "ModelSearchService"),
        ("advanced_ml", "PreditorTempoAvancado"),
        ("blockchain_integration", "GerenciadorAuditoria"),
        ("webrtc_streaming", "StreamManager"),
    ]
    
    passed = 0
    failed = 0
    
    for module_name, class_name in modules:
        try:
            module = __import__(module_name, fromlist=[class_name])
            print(f"[OK] {module_name:40}")
            passed += 1
        except Exception as e:
            print(f"[ERRO] {module_name:40} - {str(e)[:30]}")
            failed += 1
    
    print("\n" + "-"*60)
    print(f"RESULTADO: {passed} OK, {failed} ERROS")
    print("-"*60)
    
    return failed == 0

def test_endpoints():
    """Testa se a API está respondendo."""
    print("\n" + "="*60)
    print("[TESTE] VERIFICANDO ENDPOINTS")
    print("="*60)
    
    try:
        from api_p3_integration import app
        from fastapi.testclient import TestClient
        
        client = TestClient(app)
        
        endpoints = [
            ("GET", "/"),
            ("GET", "/health/live"),
            ("GET", "/health/ready"),
            ("GET", "/api/versions"),
        ]
        
        passed = 0
        failed = 0
        
        for method, path in endpoints:
            try:
                if method == "GET":
                    response = client.get(path)
                    status = "OK" if response.status_code == 200 else "ALERTA"
                    print(f"[{status}] GET {path:35} -> {response.status_code}")
                    if response.status_code == 200:
                        passed += 1
                    else:
                        failed += 1
            except Exception as e:
                print(f"[ERRO] GET {path:35}")
                failed += 1
        
        print("\n" + "-"*60)
        print(f"RESULTADO: {passed} OK, {failed} ERROS")
        print("-"*60)
        
        return failed == 0
        
    except Exception as e:
        print(f"[ALERTA] Nao foi possivel testar endpoints: {e}")
        return False

def test_database():
    """Testa conexão com banco de dados."""
    print("\n" + "="*60)
    print("[TESTE] VERIFICANDO BANCO DE DADOS")
    print("="*60)
    
    try:
        from banco_dados import BancoDados
        db = BancoDados()
        print("[OK] Conexao com banco de dados OK")
        return True
    except Exception as e:
        print(f"[ALERTA] Banco de dados: {e}")
        return False

def main():
    """Executa todos os testes."""
    print("\n" + "="*60)
    print("TESTE RÁPIDO - SISTEMA IMPRESSAO 3D v4.0")
    print("="*60)
    
    results = []
    
    # Testes
    results.append(("Imports", test_imports()))
    results.append(("Endpoints", test_endpoints()))
    results.append(("Database", test_database()))
    
    # Resumo
    print("\n" + "="*60)
    print("RESUMO DOS TESTES")
    print("="*60)
    
    for name, passed in results:
        status = "PASSOU" if passed else "FALHOU"
        print(f"{name:20} -> {status}")
    
    total_passed = sum(1 for _, p in results if p)
    total = len(results)
    
    print("\n" + "-"*60)
    print(f"RESULTADO TOTAL: {total_passed}/{total} testes passaram")
    print("-"*60)
    
    if total_passed == total:
        print("\n[SUCESSO] TODOS OS TESTES PASSARAM!")
        print("Sistema pronto para uso.")
    else:
        print(f"\n[ALERTA] {total - total_passed} teste(s) falharam.")
    
    print("\n")

if __name__ == "__main__":
    main()
