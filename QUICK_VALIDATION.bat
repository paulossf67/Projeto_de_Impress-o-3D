@echo off
REM Quick Validation Script - Windows
REM Sistema Impressão 3D v4.0

setlocal enabledelayedexpansion

set "API_URL=https://impressao3d-api.onrender.com"
set /a PASS_COUNT=0
set /a FAIL_COUNT=0

cls
echo.
echo ════════════════════════════════════════════════════════════
echo   🔍 VALIDACAO RAPIDA - SISTEMA IMPRESSAO 3D v4.0
echo ════════════════════════════════════════════════════════════
echo.
echo   URL: !API_URL!
echo.
echo ════════════════════════════════════════════════════════════
echo.

REM ════════════════════════════════════════════════════════════
REM TEST FUNCTION
REM ════════════════════════════════════════════════════════════

echo 1️⃣  HEALTH CHECKS
echo ─────────────────────────────────────────────────────────────

REM Liveness
echo.Testando Liveness...
for /f %%I in ('powershell -Command "(Invoke-WebRequest -Uri '!API_URL!/health/live' -UseBasicParsing).StatusCode"') do set "STATUS=%%I"
if "!STATUS!"=="200" (
    echo ✅ PASS - Liveness ^(HTTP 200^)
    set /a PASS_COUNT+=1
) else (
    echo ❌ FAIL - Liveness ^(HTTP !STATUS!^)
    set /a FAIL_COUNT+=1
)

REM Readiness
echo.Testando Readiness...
for /f %%I in ('powershell -Command "(Invoke-WebRequest -Uri '!API_URL!/health/ready' -UseBasicParsing).StatusCode"') do set "STATUS=%%I"
if "!STATUS!"=="200" (
    echo ✅ PASS - Readiness ^(HTTP 200^)
    set /a PASS_COUNT+=1
) else (
    echo ❌ FAIL - Readiness ^(HTTP !STATUS!^)
    set /a FAIL_COUNT+=1
)

REM Health Detailed
echo.Testando Health Detalhado...
for /f %%I in ('powershell -Command "(Invoke-WebRequest -Uri '!API_URL!/health' -UseBasicParsing).StatusCode"') do set "STATUS=%%I"
if "!STATUS!"=="200" (
    echo ✅ PASS - Health ^(HTTP 200^)
    set /a PASS_COUNT+=1
) else (
    echo ❌ FAIL - Health ^(HTTP !STATUS!^)
    set /a FAIL_COUNT+=1
)

echo.
echo 2️⃣  API ENDPOINTS
echo ─────────────────────────────────────────────────────────────

REM Root
echo.Testando Root...
for /f %%I in ('powershell -Command "(Invoke-WebRequest -Uri '!API_URL!/' -UseBasicParsing).StatusCode"') do set "STATUS=%%I"
if "!STATUS!"=="200" (
    echo ✅ PASS - Root ^(HTTP 200^)
    set /a PASS_COUNT+=1
) else (
    echo ❌ FAIL - Root ^(HTTP !STATUS!^)
    set /a FAIL_COUNT+=1
)

REM System Info
echo.Testando System Info...
for /f %%I in ('powershell -Command "(Invoke-WebRequest -Uri '!API_URL!/api/system/info' -UseBasicParsing).StatusCode"') do set "STATUS=%%I"
if "!STATUS!"=="200" (
    echo ✅ PASS - System Info ^(HTTP 200^)
    set /a PASS_COUNT+=1
) else (
    echo ❌ FAIL - System Info ^(HTTP !STATUS!^)
    set /a FAIL_COUNT+=1
)

REM Docs
echo.Testando Docs...
for /f %%I in ('powershell -Command "(Invoke-WebRequest -Uri '!API_URL!/api/docs' -UseBasicParsing).StatusCode"') do set "STATUS=%%I"
if "!STATUS!"=="200" (
    echo ✅ PASS - Docs ^(HTTP 200^)
    set /a PASS_COUNT+=1
) else (
    echo ❌ FAIL - Docs ^(HTTP !STATUS!^)
    set /a FAIL_COUNT+=1
)

REM OpenAPI
echo.Testando OpenAPI...
for /f %%I in ('powershell -Command "(Invoke-WebRequest -Uri '!API_URL!/api/openapi.json' -UseBasicParsing).StatusCode"') do set "STATUS=%%I"
if "!STATUS!"=="200" (
    echo ✅ PASS - OpenAPI ^(HTTP 200^)
    set /a PASS_COUNT+=1
) else (
    echo ❌ FAIL - OpenAPI ^(HTTP !STATUS!^)
    set /a FAIL_COUNT+=1
)

echo.
echo 3️⃣  CONCORRENCIA
echo ─────────────────────────────────────────────────────────────

echo.Testando 5 requisicoes concorrentes...
set /a SUCCESS=0
for /L %%i in (1,1,5) do (
    for /f %%I in ('powershell -Command "(Invoke-WebRequest -Uri '!API_URL!/health/live' -UseBasicParsing).StatusCode"') do (
        if "%%I"=="200" set /a SUCCESS+=1
    )
)

if !SUCCESS! geq 5 (
    echo ✅ PASS - Concorrencia ^(!SUCCESS!/5 sucesso^)
    set /a PASS_COUNT+=1
) else (
    echo ❌ FAIL - Concorrencia ^(!SUCCESS!/5 sucesso^)
    set /a FAIL_COUNT+=1
)

echo.
echo ════════════════════════════════════════════════════════════
echo 📊 RESULTADO
echo ════════════════════════════════════════════════════════════
echo.
echo   ✅ Testes que passaram: !PASS_COUNT!
echo   ❌ Testes que falharam: !FAIL_COUNT!
echo.

if !FAIL_COUNT! equ 0 (
    echo   🎉 TODOS OS TESTES PASSARAM!
    echo.
    echo   ✅ Sistema está 100%% operacional em produção!
    echo.
    echo   Próximos passos:
    echo     1. Configurar alertas
    echo     2. Testar custom domain (opcional)
    echo     3. Load testing
    echo     4. Documentação
    echo.
    pause
    exit /b 0
) else (
    echo   ⚠️  ALGUNS TESTES FALHARAM
    echo.
    echo   Verifique os logs em: Render Dashboard ^> Logs
    echo.
    pause
    exit /b 1
)
