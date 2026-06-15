@echo off
REM ================================================
REM JHONATAN TECH SOLUTIONS - VER STATUS
REM ================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo ================================================
echo  STATUS DOS SERVICOS
echo ================================================
echo.

docker-compose ps

echo.
echo ================================================
echo  TESTANDO ENDPOINTS
echo ================================================
echo.

echo Teste 1: Health da API
echo.
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:8000/health' -UseBasicParsing -TimeoutSec 5; Write-Host 'Status: OK' -ForegroundColor Green; $r.Content | ConvertFrom-Json | Format-Table } catch { Write-Host 'Status: INDISPONIVEL' -ForegroundColor Red }"

echo.
echo Teste 2: Frontend
echo.
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:3000' -UseBasicParsing -TimeoutSec 5; Write-Host 'Status: OK' -ForegroundColor Green } catch { Write-Host 'Status: INDISPONIVEL' -ForegroundColor Red }"

echo.
echo Teste 3: API Docs
echo.
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:8000/docs' -UseBasicParsing -TimeoutSec 5; Write-Host 'Status: OK' -ForegroundColor Green } catch { Write-Host 'Status: INDISPONIVEL' -ForegroundColor Red }"

echo.
echo ================================================
echo.
echo Links:
echo   Frontend:  http://localhost:3000
echo   API:       http://localhost:8000
echo   Docs:      http://localhost:8000/docs
echo.
pause
