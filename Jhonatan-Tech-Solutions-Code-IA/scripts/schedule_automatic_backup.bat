@echo off
REM ============================================================================
REM JHONATAN TECH SOLUTIONS CODE IA - Agendador de Backup Automático
REM Arquivo: schedule_automatic_backup.bat
REM Descrição: Cria uma tarefa no Windows Task Scheduler para backup diário
REM ============================================================================

setlocal enabledelayedexpansion

echo.
echo ╔════════════════════════════════════════════════════════════════════════╗
echo ║                                                                        ║
echo ║    JHONATAN TECH SOLUTIONS CODE IA - AGENDADOR DE BACKUP               ║
echo ║                                                                        ║
echo ║     Este script cria uma tarefa de backup automático diário           ║
echo ║                                                                        ║
echo ╚════════════════════════════════════════════════════════════════════════╝
echo.

REM Verificar se está executando como Admin
net session >nul 2>&1
if %errorlevel% neq 0 (
    echo [ERRO] Este script deve ser executado como Administrador
    echo.
    echo Para executar como Admin:
    echo 1. Abra o PowerShell como Administrador
    echo 2. Digite: cd "C:\caminho\do\projeto"
    echo 3. Digite: scripts\schedule_automatic_backup.bat
    echo.
    pause
    exit /b 1
)

echo [✓] Executando como Administrador

REM Definir caminho do projeto
cd /d "%~dp0\.."
set PROJECT_PATH=%CD%
set BACKUP_SCRIPT=%PROJECT_PATH%\scripts\backup_database.bat

echo [INFO] Caminho do projeto: %PROJECT_PATH%
echo [INFO] Script de backup: %BACKUP_SCRIPT%
echo.

REM Criar tarefa no Task Scheduler
echo [1] Criando tarefa no Windows Task Scheduler...
echo.

REM Nome da tarefa
set TASK_NAME="JHONATAN_TECH_BACKUP_DAILY"

REM Verificar se tarefa já existe
schtasks /query /tn %TASK_NAME% >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Tarefa já existe. Removendo...
    schtasks /delete /tn %TASK_NAME% /f
    echo [✓] Tarefa anterior removida
    echo.
)

REM Criar nova tarefa
REM Esta tarefa será executada diariamente às 02:00 AM
echo [2] Criando nova tarefa...

schtasks /create /tn %TASK_NAME% ^
    /tr "%BACKUP_SCRIPT%" ^
    /sc daily ^
    /st 02:00 ^
    /ru SYSTEM ^
    /f

if %errorlevel% equ 0 (
    echo [✓] Tarefa criada com sucesso!
    echo.
    echo [INFO] Detalhes da tarefa:
    echo   Nome: %TASK_NAME%
    echo   Script: %BACKUP_SCRIPT%
    echo   Frequência: Diariamente
    echo   Horário: 02:00 AM
    echo   Usuário: SYSTEM
    echo.
    
    REM Testar a tarefa
    echo [3] Testando a tarefa...
    schtasks /run /tn %TASK_NAME%
    
    echo [✓] Teste enviado
    echo.
    echo ╔════════════════════════════════════════════════════════════════════════╗
    echo ║                 AGENDADOR CONFIGURADO COM SUCESSO!                    ║
    echo ╚════════════════════════════════════════════════════════════════════════╝
    
) else (
    echo [ERRO] Falha ao criar tarefa
    echo.
    echo [DICA] Verifique se:
    echo   1. Você está executando como Administrador
    echo   2. O caminho do script existe
    echo   3. Não há caracteres especiais no caminho
    echo.
    pause
    exit /b 1
)

echo.
echo Comandos úteis:
echo.
echo   Ver status da tarefa:
echo   schtasks /query /tn "JHONATAN_TECH_BACKUP_DAILY"
echo.
echo   Executar tarefa manualmente:
echo   schtasks /run /tn "JHONATAN_TECH_BACKUP_DAILY"
echo.
echo   Remover tarefa:
echo   schtasks /delete /tn "JHONATAN_TECH_BACKUP_DAILY" /f
echo.
echo   Ver histórico de execuções:
echo   Get-TaskScheduler -TaskName "JHONATAN_TECH_BACKUP_DAILY" (PowerShell)
echo.

pause
