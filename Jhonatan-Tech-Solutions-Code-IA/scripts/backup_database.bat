@echo off
REM ============================================================================
REM JHONATAN TECH SOLUTIONS CODE IA - Backup Automático
REM Arquivo: backup_database.bat
REM Descrição: Script para fazer backup do banco de dados PostgreSQL
REM ============================================================================

setlocal enabledelayedexpansion

echo.
echo ╔════════════════════════════════════════════════════════════════════════╗
echo ║                                                                        ║
echo ║        JHONATAN TECH SOLUTIONS CODE IA - BACKUP AUTOMÁTICO            ║
echo ║                                                                        ║
echo ║     Este script faz backup automático do banco de dados               ║
echo ║                                                                        ║
echo ╚════════════════════════════════════════════════════════════════════════╝
echo.

REM Variáveis de ambiente
set DB_HOST=localhost
set DB_PORT=5432
set DB_NAME=jhonatan_db
set DB_USER=postgres
set BACKUP_DIR=backups

REM Criar diretório de backup se não existir
if not exist "%BACKUP_DIR%" mkdir "%BACKUP_DIR%"

REM Gerar timestamp
for /f "tokens=2-4 delims=/ " %%a in ('date /t') do (set mydate=%%c%%a%%b)
for /f "tokens=1-2 delims=/:" %%a in ('time /t') do (set mytime=%%a%%b)
set timestamp=%mydate%_%mytime%

echo [INFO] Iniciando backup do banco de dados...
echo [INFO] Data/Hora: %timestamp%
echo.

REM Pedir senha do PostgreSQL (se necessário)
REM Você pode comentar a linha abaixo se configurou .pgpass
echo [INFO] Você será solicitado a inserir a senha do PostgreSQL
echo.

REM Fazer backup usando pg_dump
echo [1] Executando pg_dump...
set backup_file=%BACKUP_DIR%\backup_%DB_NAME%_%timestamp%.sql

pg_dump --host=%DB_HOST% --port=%DB_PORT% --username=%DB_USER% --format=plain > "%backup_file%"

if %errorlevel% equ 0 (
    echo [✓] Arquivo SQL criado com sucesso: %backup_file%
    
    REM Comprimir arquivo
    echo [2] Comprimindo arquivo...
    
    REM Usar 7-Zip se disponível (mais eficiente)
    if exist "C:\Program Files\7-Zip\7z.exe" (
        "C:\Program Files\7-Zip\7z.exe" a "%backup_file%.zip" "%backup_file%" -tzip
        if %errorlevel% equ 0 (
            echo [✓] Arquivo comprimido: %backup_file%.zip
            del "%backup_file%"
        ) else (
            echo [ERRO] Erro ao comprimir com 7-Zip
        )
    ) else (
        REM Tentar com PowerShell
        powershell -nologo -noprofile -command "Compress-Archive -Path '%backup_file%' -DestinationPath '%backup_file%.zip' -Force"
        if %errorlevel% equ 0 (
            echo [✓] Arquivo comprimido: %backup_file%.zip
            del "%backup_file%"
        ) else (
            echo [AVISO] Arquivo não foi comprimido (instale 7-Zip)
        )
    )
    
    REM Obter tamanho do arquivo
    for %%A in ("%backup_file%.zip") do set "file_size=%%~zA"
    echo [INFO] Tamanho do backup: %file_size% bytes
    
    echo.
    echo ╔════════════════════════════════════════════════════════════════════════╗
    echo ║                    BACKUP CONCLUÍDO COM SUCESSO!                      ║
    echo ╚════════════════════════════════════════════════════════════════════════╝
    
) else (
    echo [ERRO] Falha ao criar backup
    echo [ERRO] Verifique se PostgreSQL está instalado e no PATH
    echo.
    echo Para adicionar PostgreSQL ao PATH:
    echo 1. Abra Variáveis de Ambiente do Sistema
    echo 2. Adicione C:\Program Files\PostgreSQL\XX\bin ao PATH
    pause
    exit /b 1
)

REM Limpeza de backups antigos (mais de 30 dias)
echo.
echo [3] Limpando backups antigos (mais de 30 dias)...

for /f "delims=" %%A in ('powershell -nologo -noprofile -command "(Get-ChildItem '%BACKUP_DIR%\backup_*.zip' | Where-Object {((Get-Date) - $_.LastWriteTime).Days -gt 30}).FullName"') do (
    echo [INFO] Removendo: %%A
    del "%%A"
)

echo [✓] Limpeza concluída

echo.
echo [INFO] Script finalizado em: %date% %time%
echo.

pause
