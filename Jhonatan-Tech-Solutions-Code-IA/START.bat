@echo off
REM ================================================
REM JHONATAN TECH SOLUTIONS - INICIAR SERVICOS
REM ================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo Iniciando servicos JHONATAN TECH SOLUTIONS...
echo.

REM Start
docker-compose up -d

if %errorlevel% neq 0 (
    echo.
    echo ERRO: Falha ao iniciar servicos!
    echo.
    pause
    exit /b 1
)

echo.
echo Aguardando 20 segundos para os servicos ficarem prontos...
timeout /t 20 /nobreak

echo.
echo ================================================
echo STATUS DOS SERVICOS:
echo ================================================
docker-compose ps

echo.
echo ================================================
echo.
echo Seus aplicativos estao prontos:
echo.
echo   Frontend:  http://localhost:3000
echo   API:       http://localhost:8000
echo   Docs:      http://localhost:8000/docs
echo.
echo Pressione qualquer tecla para fechar...
pause
