@echo off
REM ============================================================================
REM JHONATAN TECH SOLUTIONS CODE IA - INÍCIO RÁPIDO
REM Arquivo: START_QUICK.bat
REM Descrição: Script para iniciar o sistema rapidamente
REM ============================================================================

setlocal enabledelayedexpansion

echo.
echo ╔════════════════════════════════════════════════════════════════════════╗
echo ║                                                                        ║
echo ║     JHONATAN TECH SOLUTIONS CODE IA - INÍCIO RÁPIDO                   ║
echo ║                                                                        ║
echo ║     Este script inicia o sistema completo                             ║
echo ║                                                                        ║
echo ╚════════════════════════════════════════════════════════════════════════╝
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python não está instalado
    echo Baixe em: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [✓] Python encontrado

REM Verificar se venv existe
if not exist "venv" (
    echo.
    echo [1] Criando ambiente virtual...
    python -m venv venv
    echo [✓] Venv criado
)

echo.
echo [2] Ativando ambiente virtual...
call venv\Scripts\activate.bat

echo.
echo [3] Verificando dependências...
pip list > nul 2>&1

echo.
echo [4] Verificando PostgreSQL...
psql --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [AVISO] PostgreSQL não encontrado no PATH
    echo Execute: scripts\backup_database.bat para configurar
) else (
    echo [✓] PostgreSQL encontrado
)

echo.
echo [5] Verificando arquivo .env...
if not exist ".env" (
    echo [AVISO] Arquivo .env não encontrado
    echo Copie de .env.example
    if exist ".env.example" (
        copy .env.example .env
        echo [✓] .env criado de .env.example
        echo [IMPORTANTE] Edite .env com suas credenciais!
    )
)

echo.
echo ╔════════════════════════════════════════════════════════════════════════╗
echo ║                                                                        ║
echo ║                   PRONTO PARA INICIAR!                                ║
echo ║                                                                        ║
echo ╚════════════════════════════════════════════════════════════════════════╝

echo.
echo Escolha uma opção:
echo.
echo [1] Iniciar FastAPI (http://localhost:8000)
echo [2] Iniciar com auto-reload
echo [3] Rodar testes
echo [4] Ver documentação (Swagger)
echo [5] Fazer backup
echo [6] Sair
echo.

set /p choice="Digite sua escolha (1-6): "

if "%choice%"=="1" (
    echo.
    echo [INFO] Iniciando FastAPI...
    python -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000
) else if "%choice%"=="2" (
    echo.
    echo [INFO] Iniciando FastAPI com auto-reload...
    python -m uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
) else if "%choice%"=="3" (
    echo.
    echo [INFO] Rodando testes...
    pytest backend\tests\ -v --cov=backend
) else if "%choice%"=="4" (
    echo.
    echo [INFO] Abrindo Swagger...
    start http://localhost:8000/docs
) else if "%choice%"=="5" (
    echo.
    echo [INFO] Fazendo backup...
    call scripts\backup_database.bat
) else (
    echo [INFO] Saindo...
    exit /b 0
)

pause
