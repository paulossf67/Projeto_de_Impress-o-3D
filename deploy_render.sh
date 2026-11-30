#!/bin/bash
# Sistema Impressão 3D v4.0 - Deploy Automático para Render.com
#
# Uso:
#   chmod +x deploy_render.sh
#   ./deploy_render.sh

set -e

echo "════════════════════════════════════════════════════════════════"
echo "  🚀 DEPLOY AUTOMÁTICO - RENDER.COM"
echo "════════════════════════════════════════════════════════════════"
echo ""

# 1. Verificar pré-requisitos
echo "1️⃣  Verificando pré-requisitos..."

if ! command -v git &> /dev/null; then
    echo "❌ Git não encontrado. Instale git primeiro."
    exit 1
fi

if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 não encontrado. Instale Python 3.8+ primeiro."
    exit 1
fi

echo "   ✅ Git: $(git --version)"
echo "   ✅ Python: $(python3 --version)"
echo ""

# 2. Setup Python
echo "2️⃣  Setup automático de produção..."
python3 setup_production.py --render

echo ""
echo "════════════════════════════════════════════════════════════════"
echo "  📋 PRÓXIMOS PASSOS - RENDER.COM"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "1. Abra https://render.com e faça login com GitHub"
echo ""

echo "2. Clique em 'New +' > 'Web Service'"
echo ""

echo "3. Selecione seu repositório:"
echo "   Repository: Projeto_de_Impress-o-3D"
echo "   Branch: master"
echo ""

echo "4. Configure o serviço:"
echo "   - Name: impressao3d-api"
echo "   - Region: São Paulo (or closest)"
echo "   - Runtime: Python 3"
echo "   - Build Command: pip install -r requirements.txt"
echo "   - Start Command: uvicorn api_p3_integration:app --host 0.0.0.0 --port \$PORT"
echo ""

echo "5. Vá para 'Advanced' e configure:"
echo "   - Health Check Path: /health/live"
echo "   - Auto-Deploy: ON"
echo ""

echo "6. Adicione Environment Variables (veja .env.production):"
echo "   ENVIRONMENT: production"
echo "   LOG_LEVEL: INFO"
echo "   SECRET_KEY: [copie do arquivo]"
echo "   JWT_SECRET: [copie do arquivo]"
echo "   DATABASE_URL: [gerado pelo PostgreSQL]"
echo "   REDIS_URL: [gerado pelo Redis]"
echo ""

echo "7. Clique em 'Create Web Service'"
echo ""

echo "8. Adicione PostgreSQL Database:"
echo "   - New +: PostgreSQL"
echo "   - Name: impressao3d-db"
echo "   - Database: impressao3d"
echo "   - User: appuser"
echo ""

echo "9. Adicione Redis Cache:"
echo "   - New +: Redis"
echo "   - Name: impressao3d-cache"
echo ""

echo "10. Conecte ao Web Service:"
echo "    - Settings > Environment Variables"
echo "    - Add DATABASE_URL e REDIS_URL"
echo ""

echo "11. Clique 'Deploy'"
echo ""

echo "════════════════════════════════════════════════════════════════"
echo "  ✅ URLs Finais"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "API:        https://impressao3d-api.onrender.com"
echo "Docs:       https://impressao3d-api.onrender.com/api/docs"
echo "Health:     https://impressao3d-api.onrender.com/health/live"
echo "Metrics:    https://impressao3d-api.onrender.com/metrics"
echo ""

echo "════════════════════════════════════════════════════════════════"
echo "  🔗 Dúvidas?"
echo "════════════════════════════════════════════════════════════════"
echo ""

echo "• Render Docs:    https://docs.render.com"
echo "• FastAPI:        https://fastapi.tiangolo.com"
echo "• PostgreSQL:     https://www.postgresql.org/docs"
echo "• Redis:          https://redis.io/docs"
echo ""

echo "✨ Pronto! Seu sistema estará em produção em ~5 minutos! 🚀"
echo ""
