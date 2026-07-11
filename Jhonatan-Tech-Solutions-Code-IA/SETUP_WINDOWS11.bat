@echo off
REM ============================================================================
REM JHONATAN TECH SOLUTIONS CODE IA - Setup Completo para Windows 11
REM ============================================================================

setlocal enabledelayedexpansion

echo.
echo ╔════════════════════════════════════════════════════════════════════════╗
echo ║                                                                        ║
echo ║     JHONATAN TECH SOLUTIONS CODE IA - SETUP WINDOWS 11                ║
echo ║                                                                        ║
echo ║     Este script configura o sistema completo                          ║
echo ║                                                                        ║
echo ╚════════════════════════════════════════════════════════════════════════╝
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Python não está instalado ou não está no PATH
    echo Baixe em: https://www.python.org/downloads/
    pause
    exit /b 1
)

echo [✓] Python encontrado

REM Verificar se Git está instalado
git --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [AVISO] Git não está instalado
    echo Baixe em: https://git-scm.com/download/win
    echo Continuando...
)

REM Verificar se Docker está instalado
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo [AVISO] Docker não está instalado
    echo Baixe em: https://www.docker.com/products/docker-desktop
    echo Continuando...
) else (
    echo [✓] Docker encontrado
)

echo.
echo [1] Criando ambiente virtual...
if not exist "venv" (
    python -m venv venv
    echo [✓] Venv criado
) else (
    echo [✓] Venv já existe
)

echo.
echo [2] Ativando ambiente virtual...
call venv\Scripts\activate.bat
echo [✓] Venv ativado

echo.
echo [3] Atualizando pip...
python -m pip install --upgrade pip setuptools wheel
echo [✓] Pip atualizado

echo.
echo [4] Instalando dependências principais...
pip install fastapi uvicorn sqlalchemy psycopg2-binary python-dotenv pydantic

echo.
echo [5] Instalando dependências do banco de dados...
pip install alembic sqlalchemy psycopg2-binary

echo.
echo [6] Instalando dependências de segurança...
pip install bcrypt python-jose python-multipart passlib

echo.
echo [7] Instalando dependências de IA/LLM...
pip install openai anthropic google-generativeai ollama

echo.
echo [8] Instalando dependências de DevOps...
pip install docker boto3 stripe

echo.
echo [9] Instalando dependências de testes...
pip install pytest pytest-asyncio pytest-cov pytest-mock

echo.
echo [10] Instalando outras dependências...
pip install redis websockets websocket-client pillow requests

echo.
echo [✓] Todas as dependências instaladas!

echo.
echo [INFO] Gerando arquivo requirements.txt...
pip freeze > requirements.txt
echo [✓] requirements.txt gerado

echo.
echo ╔════════════════════════════════════════════════════════════════════════╗
echo ║                   SETUP CONCLUÍDO COM SUCESSO!                        ║
echo ╚════════════════════════════════════════════════════════════════════════╝

echo.
echo Próximos passos:
echo.
echo 1. Configure as variáveis de ambiente em .env
echo    (Copie de .env.example se necessário)
echo.
echo 2. Inicie o sistema:
echo    python -m uvicorn backend.app.main:app --reload
echo.
echo 3. Acesse o Swagger:
echo    http://localhost:8000/docs
echo.

pause
