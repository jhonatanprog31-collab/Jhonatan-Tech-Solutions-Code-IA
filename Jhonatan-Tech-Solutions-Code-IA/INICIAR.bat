@echo off
REM ================================================
REM JHONATAN - INICIAR SISTEMA COMPLETO
REM ================================================

cd /d "%~dp0"

echo.
echo =========================================
echo  JHONATAN TECH SOLUTIONS
echo  Iniciando Sistema...
echo =========================================
echo.

REM Verificar se Docker está rodando
echo Verificando Docker...
docker info >nul 2>&1
if %errorlevel% neq 0 (
    echo.
    echo ERRO: Docker Desktop nao esta aberto!
    echo Por favor abra Docker Desktop e tente novamente.
    echo.
    pause
    exit /b 1
)

echo Docker OK
echo.

REM Iniciar containers
echo Iniciando containers...
docker-compose up -d

REM Aguardar 
echo.
echo Aguardando 25 segundos para tudo ficar pronto...
timeout /t 25 /nobreak

REM Mostrar status
echo.
echo =========================================
echo STATUS:
echo =========================================
docker-compose ps

echo.
echo =========================================
echo PRONTO! Aplicativo rodando:
echo =========================================
echo.
echo  Frontend:  http://localhost:3000
echo  API:       http://localhost:8000
echo  Docs:      http://localhost:8000/docs
echo  Health:    http://localhost:8000/health
echo.
echo =========================================
echo.
echo Digite 'exit' para fechar esta janela
echo ou simplesmente feche a janela
echo.
pause
