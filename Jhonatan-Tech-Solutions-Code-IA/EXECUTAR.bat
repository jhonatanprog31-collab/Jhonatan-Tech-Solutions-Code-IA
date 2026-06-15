@echo off
REM ================================================
REM JHONATAN TECH SOLUTIONS - MENU PRINCIPAL
REM ================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

:menu
cls
echo.
echo ================================================
echo  JHONATAN TECH SOLUTIONS CODE AI
echo  Menu Principal
echo ================================================
echo.
echo Escolha uma opcao:
echo.
echo   1 = Iniciar servicos (START.bat)
echo   2 = Parar servicos (STOP.bat)
echo   3 = Ver status (STATUS.bat)
echo   4 = Ver logs (LOGS.bat)
echo   5 = Fazer setup completo (SETUP.bat)
echo   6 = Testar endpoints (TEST.bat)
echo   7 = Limpar tudo (CLEAN.bat)
echo   0 = Sair
echo.
set /p choice="Digite uma opcao (0-7): "

if "%choice%"=="1" call START.bat && goto menu
if "%choice%"=="2" call STOP.bat && goto menu
if "%choice%"=="3" call STATUS.bat && goto menu
if "%choice%"=="4" call LOGS.bat && goto menu
if "%choice%"=="5" call SETUP.bat && goto menu
if "%choice%"=="6" call TEST.bat && goto menu
if "%choice%"=="7" call CLEAN.bat && goto menu
if "%choice%"=="0" goto fim

echo.
echo Opcao invalida! Tente novamente.
pause
goto menu

:fim
echo.
echo Saindo...
exit /b 0
