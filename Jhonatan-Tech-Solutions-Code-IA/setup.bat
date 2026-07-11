@echo off
REM Colors and setup script for Windows
setlocal enabledelayedexpansion

cls
echo.
echo ===============================================================
echo  Jhonatan Tech Solutions IA - Windows Setup
echo ===============================================================
echo.

REM Check prerequisites
echo Checking prerequisites...

docker --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker is not installed
    pause
    exit /b 1
)
echo [OK] Docker installed

docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo [ERROR] Docker Compose is not installed
    pause
    exit /b 1
)
echo [OK] Docker Compose installed

REM Create .env if not exists
if not exist .env (
    echo Creating .env file...
    copy .env.example .env
    echo [OK] .env file created
) else (
    echo [OK] .env file exists
)

REM Build Docker images
echo.
echo Building Docker images...
docker-compose build
if errorlevel 1 (
    echo [ERROR] Failed to build Docker images
    pause
    exit /b 1
)
echo [OK] Docker images built successfully

REM Start services
echo.
echo Starting services...
docker-compose up -d
if errorlevel 1 (
    echo [ERROR] Failed to start services
    pause
    exit /b 1
)
echo [OK] Services started

REM Wait for services
echo.
echo Waiting for services to be ready (10 seconds)...
timeout /t 10 /nobreak

REM Print access information
echo.
echo ===============================================================
echo  Setup Complete!
echo ===============================================================
echo.
echo Access your application:
echo   Frontend:     http://localhost:3000
echo   API:          http://localhost:8000
echo   API Docs:     http://localhost:8000/docs
echo.
echo Useful commands:
echo   View logs:    docker-compose logs -f
echo   Stop:         docker-compose down
echo   Restart:      docker-compose restart
echo.
echo Ready to code! [ENTER to continue]
echo ===============================================================
pause
