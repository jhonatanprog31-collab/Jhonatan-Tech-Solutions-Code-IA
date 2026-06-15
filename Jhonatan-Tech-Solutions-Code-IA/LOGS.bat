@echo off
REM ================================================
REM JHONATAN TECH SOLUTIONS - VER LOGS
REM ================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo Mostrando logs (Press Ctrl+C para parar)...
echo.

docker-compose logs -f

pause
