@echo off
REM ================================================
REM JHONATAN - VER STATUS E TESTAR
REM ================================================

cd /d "%~dp0"

echo.
echo =========================================
echo  STATUS DO SISTEMA
echo =========================================
docker-compose ps

echo.
echo =========================================
echo  TESTANDO ENDPOINTS
echo =========================================
echo.

echo [1] Testando Health da API...
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:8000/health' -UseBasicParsing -TimeoutSec 5; if ($r.StatusCode -eq 200) { Write-Host '    OK - API respondendo' -ForegroundColor Green } else { Write-Host '    ERRO' -ForegroundColor Red } } catch { Write-Host '    ERRO - API nao acessivel' -ForegroundColor Red }"

echo [2] Testando Status da API...
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:8000/api/status' -UseBasicParsing -TimeoutSec 5; if ($r.StatusCode -eq 200) { Write-Host '    OK - Status respondendo' -ForegroundColor Green } else { Write-Host '    ERRO' -ForegroundColor Red } } catch { Write-Host '    ERRO - Status nao acessivel' -ForegroundColor Red }"

echo [3] Testando Frontend...
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:3000' -UseBasicParsing -TimeoutSec 5; if ($r.StatusCode -eq 200) { Write-Host '    OK - Frontend carregando' -ForegroundColor Green } else { Write-Host '    ERRO' -ForegroundColor Red } } catch { Write-Host '    ERRO - Frontend nao acessivel' -ForegroundColor Red }"

echo [4] Testando Docs da API...
powershell -Command "try { $r = Invoke-WebRequest -Uri 'http://localhost:8000/docs' -UseBasicParsing -TimeoutSec 5; if ($r.StatusCode -eq 200) { Write-Host '    OK - Docs carregando' -ForegroundColor Green } else { Write-Host '    ERRO' -ForegroundColor Red } } catch { Write-Host '    ERRO - Docs nao acessivel' -ForegroundColor Red }"

echo.
echo =========================================
echo  LINKS PARA ACESSAR
echo =========================================
echo.
echo  Frontend:  http://localhost:3000
echo  API:       http://localhost:8000
echo  Docs:      http://localhost:8000/docs
echo  Health:    http://localhost:8000/health
echo.

pause
