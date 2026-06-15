@echo off
REM ================================================
REM JHONATAN TECH SOLUTIONS - SETUP COMPLETO
REM ================================================
REM Este script faz setup completo do projeto
REM ================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo ================================================
echo  JHONATAN TECH SOLUTIONS - SETUP COMPLETO
echo ================================================
echo.

REM Verificar Docker
echo [1/5] Verificando Docker...
docker --version >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ERRO: Docker nao esta instalado!
    echo.
    echo Por favor instale Docker Desktop em:
    echo https://www.docker.com/products/docker-desktop
    echo.
    pause
    exit /b 1
)
echo OK: Docker encontrado
echo.

REM Verificar Docker Compose
echo [2/5] Verificando Docker Compose...
docker-compose --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ERRO: Docker Compose nao esta instalado!
    pause
    exit /b 1
)
echo OK: Docker Compose encontrado
echo.

REM Criar .env se nao existir
echo [3/5] Configurando ambiente...
if not exist .env (
    copy .env.example .env >nul
    echo OK: Arquivo .env criado
) else (
    echo OK: Arquivo .env ja existe
)
echo.

REM Build images
echo [4/5] Construindo imagens Docker...
echo (Isso pode levar alguns minutos na primeira vez)
echo.
docker-compose build --no-cache
if %errorlevel% neq 0 (
    echo.
    echo ERRO: Falha ao construir imagens!
    pause
    exit /b 1
)
echo.
echo OK: Imagens construidas com sucesso
echo.

REM Start services
echo [5/5] Iniciando servicos...
docker-compose up -d
if %errorlevel% neq 0 (
    echo ERRO: Falha ao iniciar servicos!
    pause
    exit /b 1
)
echo.
echo OK: Servicos iniciados!
echo.

REM Wait
echo Aguardando 20 segundos para os servicos ficarem prontos...
timeout /t 20 /nobreak

echo.
echo ================================================
echo SERVICOS EM EXECUCAO:
echo ================================================
docker-compose ps
echo.
echo ================================================
echo.
echo SUCESSO! Seu aplicativo esta pronto!
echo.
echo Acesse em seu navegador:
echo   Frontend:  http://localhost:3000
echo   API:       http://localhost:8000
echo   API Docs:  http://localhost:8000/docs
echo   Health:    http://localhost:3000/health
echo.
echo Comandos uteis:
echo   Ver logs:      docker-compose logs -f
echo   Parar:         docker-compose stop
echo   Reiniciar:     docker-compose restart
echo   Ver status:    docker-compose ps
echo.
echo Pressione qualquer tecla para fechar...
pause
