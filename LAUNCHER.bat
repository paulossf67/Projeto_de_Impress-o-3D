@echo off
REM Launcher Profissional - Sistema Impress?o 3D v4.0
REM =====================================================

echo.
echo ??????????????????????????????????????????????????????????
echo ?   Sistema de Impress?o 3D v4.0 - Launcher             ?
echo ?   Enterprise Edition                                   ?
echo ??????????????????????????????????????????????????????????
echo.

setlocal enabledelayedexpansion

REM Verificar Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ? ERRO: Python n?o encontrado!
    echo.
    echo Instale Python 3.11+ em: https://www.python.org
    pause
    exit /b 1
)

echo ? Python encontrado
echo.

REM Menu de op??es
echo Escolha uma op??o:
echo.
echo [1] ???  GUI Desktop (CustomTkinter)
echo [2] ?? API REST (FastAPI)
echo [3] ?? Dashboard (Streamlit)
echo [4] ?? Testar Tudo
echo [5] ??  Instalar Depend?ncias
echo [6] ?? Limpeza
echo.

set /p choice="Digite a op??o (1-6): "

if "%choice%"=="1" (
    echo.
    echo ?? Iniciando GUI...
    python main.py
) else if "%choice%"=="2" (
    echo.
    echo ?? Iniciando API...
    uvicorn api_p3_integration:app --reload --host 0.0.0.0 --port 8000
) else if "%choice%"=="3" (
    echo.
    echo ?? Iniciando Dashboard...
    streamlit run streamlit_app.py
) else if "%choice%"=="4" (
    echo.
    echo ?? Rodando Testes...
    python -m pytest tests/ -v --cov
) else if "%choice%"=="5" (
    echo.
    echo ??  Instalando Depend?ncias...
    pip install -r requirements.txt
    echo.
    echo ? Depend?ncias instaladas!
) else if "%choice%"=="6" (
    echo.
    echo ?? Limpando arquivos...
    del /s /q __pycache__ 2>nul
    rmdir /s /q build 2>nul
    rmdir /s /q dist 2>nul
    rmdir /s /q *.egg-info 2>nul
    echo ? Limpeza conclu?da!
) else (
    echo.
    echo ? Op??o inv?lida!
)

echo.
pause


REM ════════════════════════════════════════════════════════════
REM DESENVOLVEDOR: Paulo Sérgio Santos Fontes
REM TELEFONE: 79 9 8805-6632
REM IA: Claude (Anthropic)
REM ════════════════════════════════════════════════════════════
