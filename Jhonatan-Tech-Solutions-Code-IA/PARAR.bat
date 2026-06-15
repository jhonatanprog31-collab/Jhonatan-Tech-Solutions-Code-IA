@echo off
REM ================================================
REM JHONATAN - PARAR SISTEMA
REM ================================================

cd /d "%~dp0"

echo.
echo Parando sistema...
echo.

docker-compose stop

echo.
echo Sistema parado!
echo.
echo Para ver status:         docker-compose ps
echo Para ver logs:           docker-compose logs -f
echo Para remover tudo:       docker-compose down -v
echo.

pause
