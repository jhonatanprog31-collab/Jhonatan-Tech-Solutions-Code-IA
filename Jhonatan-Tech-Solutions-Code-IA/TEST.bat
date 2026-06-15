@echo off
REM ================================================
REM JHONATAN TECH SOLUTIONS - TESTAR ENDPOINTS
REM ================================================

setlocal enabledelayedexpansion
cd /d "%~dp0"

echo.
echo ================================================
echo  TESTANDO ENDPOINTS
echo ================================================
echo.

echo [1/5] Verificando se docker-compose ps funciona...
docker-compose ps
if %errorlevel% neq 0 (
    echo ERRO: Docker compose nao esta respondendo
    echo Execute primeiro: .\START.bat
    pause
    exit /b 1
)
echo OK
echo.

echo [2/5] Testando Health da API...
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:8000/health' -UseBasicParsing -TimeoutSec 5; if ($r.StatusCode -eq 200) { Write-Host 'OK: API Health respondendo' -ForegroundColor Green } else { Write-Host 'ERRO: Status ' $r.StatusCode -ForegroundColor Red } } catch { Write-Host 'ERRO: API nao esta respondendo' -ForegroundColor Red }"
echo.

echo [3/5] Testando Status da API...
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:8000/api/status' -UseBasicParsing -TimeoutSec 5; if ($r.StatusCode -eq 200) { Write-Host 'OK: API Status respondendo' -ForegroundColor Green; Write-Host $r.Content } else { Write-Host 'ERRO: Status ' $r.StatusCode -ForegroundColor Red } } catch { Write-Host 'ERRO: API nao esta respondendo' -ForegroundColor Red }"
echo.

echo [4/5] Testando Linguagens Suportadas...
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:8000/api/code/languages' -UseBasicParsing -TimeoutSec 5; if ($r.StatusCode -eq 200) { Write-Host 'OK: Linguagens respondendo' -ForegroundColor Green; Write-Host $r.Content } else { Write-Host 'ERRO: Status ' $r.StatusCode -ForegroundColor Red } } catch { Write-Host 'ERRO: API nao esta respondendo' -ForegroundColor Red }"
echo.

echo [5/5] Testando Frontend...
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:3000' -UseBasicParsing -TimeoutSec 5; if ($r.StatusCode -eq 200) { Write-Host 'OK: Frontend respondendo' -ForegroundColor Green } else { Write-Host 'ERRO: Status ' $r.StatusCode -ForegroundColor Red } } catch { Write-Host 'ERRO: Frontend nao esta respondendo' -ForegroundColor Red }"
echo.

echo ================================================
echo TESTES CONCLUIDOS
echo ================================================
echo.
echo Links para acessar:
echo   Frontend:  http://localhost:3000
echo   API Docs:  http://localhost:8000/docs
echo   Health:    http://localhost:8000/health
echo.
pause
