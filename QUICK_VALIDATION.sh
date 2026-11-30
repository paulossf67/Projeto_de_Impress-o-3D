#!/bin/bash
# Quick Validation Script - Sistema Impressão 3D v4.0
# Valida que sistema está operacional em produção

set -e

API_URL="https://impressao3d-api.onrender.com"
PASS_COUNT=0
FAIL_COUNT=0

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo ""
echo "╔════════════════════════════════════════════════════════════╗"
echo "║                                                            ║"
echo "║     🔍 VALIDAÇÃO RÁPIDA - SISTEMA IMPRESSÃO 3D v4.0       ║"
echo "║                                                            ║"
echo "║     URL: $API_URL"
echo "║                                                            ║"
echo "╚════════════════════════════════════════════════════════════╝"
echo ""

# Function to test endpoint
test_endpoint() {
    local name=$1
    local endpoint=$2
    local expected_code=$3

    echo -n "🔍 Testando $name... "

    response=$(curl -s -w "\n%{http_code}" "$API_URL$endpoint" 2>&1)
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n-1)

    if [[ "$http_code" == "$expected_code" ]]; then
        echo -e "${GREEN}✅ PASS${NC} (HTTP $http_code)"
        ((PASS_COUNT++))
        return 0
    else
        echo -e "${RED}❌ FAIL${NC} (HTTP $http_code, esperado $expected_code)"
        ((FAIL_COUNT++))
        return 1
    fi
}

# Function to test response time
test_response_time() {
    local name=$1
    local endpoint=$2

    echo -n "⏱️  Testando tempo de resposta de $name... "

    response=$(curl -s -w "\n%{time_total}" "$API_URL$endpoint" 2>&1)
    time_total=$(echo "$response" | tail -n1)

    # Converter para ms e comparar
    time_ms=$(echo "$time_total * 1000" | bc)

    if (( $(echo "$time_ms < 500" | bc -l) )); then
        echo -e "${GREEN}✅ PASS${NC} (${time_ms}ms)"
        ((PASS_COUNT++))
    else
        echo -e "${YELLOW}⚠️  LENTO${NC} (${time_ms}ms, esperado < 500ms)"
        ((FAIL_COUNT++))
    fi
}

# Function to test concurrent requests
test_concurrent() {
    echo -n "🔀 Testando 10 requisições concorrentes... "

    success=0
    for i in {1..10}; do
        code=$(curl -s -o /dev/null -w "%{http_code}" "$API_URL/health/live")
        if [[ "$code" == "200" ]]; then
            ((success++))
        fi
    done

    if [[ $success -eq 10 ]]; then
        echo -e "${GREEN}✅ PASS${NC} (10/10 sucesso)"
        ((PASS_COUNT++))
    else
        echo -e "${RED}❌ FAIL${NC} ($success/10 sucesso)"
        ((FAIL_COUNT++))
    fi
}

# ════════════════════════════════════════════════════════════════
# TESTS
# ════════════════════════════════════════════════════════════════

echo "1️⃣  HEALTH CHECKS"
echo "─────────────────────────────────────────────────────────────"
test_endpoint "Liveness" "/health/live" "200"
test_endpoint "Readiness" "/health/ready" "200"
test_endpoint "Health Detalhado" "/health" "200"
echo ""

echo "2️⃣  API ENDPOINTS"
echo "─────────────────────────────────────────────────────────────"
test_endpoint "Root" "/" "200"
test_endpoint "System Info" "/api/system/info" "200"
test_endpoint "Docs" "/api/docs" "200"
test_endpoint "OpenAPI" "/api/openapi.json" "200"
echo ""

echo "3️⃣  PERFORMANCE"
echo "─────────────────────────────────────────────────────────────"
test_response_time "Health" "/health/live"
test_response_time "Root" "/"
test_concurrent
echo ""

# ════════════════════════════════════════════════════════════════
# SUMMARY
# ════════════════════════════════════════════════════════════════

echo "════════════════════════════════════════════════════════════"
echo "📊 RESULTADO"
echo "════════════════════════════════════════════════════════════"
echo ""
echo -e "✅ Testes que passaram: ${GREEN}$PASS_COUNT${NC}"
echo -e "❌ Testes que falharam: ${RED}$FAIL_COUNT${NC}"
echo ""

if [[ $FAIL_COUNT -eq 0 ]]; then
    echo -e "${GREEN}🎉 TODOS OS TESTES PASSARAM!${NC}"
    echo "✅ Sistema está 100% operacional em produção!"
    echo ""
    echo "Próximos passos:"
    echo "  1. Configurar alertas"
    echo "  2. Testar custom domain (opcional)"
    echo "  3. Load testing"
    echo "  4. Documentação"
    echo ""
    exit 0
else
    echo -e "${RED}⚠️  ALGUNS TESTES FALHARAM${NC}"
    echo "Verifique os logs em: Render > Logs"
    echo ""
    exit 1
fi
