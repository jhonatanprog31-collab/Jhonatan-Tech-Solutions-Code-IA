@echo off
REM ================================================
REM JHONATAN TECH SOLUTIONS - PARAR SERVICOS
REM ================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo Parando servicos...
echo.

docker-compose stop

echo.
echo Servicos parados com sucesso!
echo.
echo Para remover containers e volumes:
echo   docker-compose down -v
echo.
pause
