@echo off
REM ================================================
REM JHONATAN TECH SOLUTIONS - LIMPAR TUDO
REM ================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo AVISO: Isso vai deletar todos os containers e volumes!
echo.
set /p confirm="Tem certeza? Digite 'sim' para continuar: "

if /i not "%confirm%"=="sim" (
    echo Cancelado.
    pause
    exit /b 0
)

echo.
echo Parando e removendo containers...
docker-compose down -v

echo.
echo Limpando Docker...
docker system prune -f

echo.
echo Limpeza concluida!
echo.
pause
