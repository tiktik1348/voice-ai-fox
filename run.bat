@echo off
REM VoiceAI Fox - Quick Start Script for Windows

echo 🦊 VoiceAI Fox - Startup Script
echo ================================

REM Check Python
python --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Python is not installed
    exit /b 1
)

for /f "tokens=*" %%i in ('python --version') do set PYTHON_VERSION=%%i
echo ✓ %PYTHON_VERSION% found

REM Check virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat

REM Install dependencies
echo Installing dependencies...
pip install --quiet -r requirements.txt

REM Check .env file
if not exist ".env" (
    echo Creating .env file from template...
    copy .env.example .env
    echo ⚠️  Please edit .env file with your configuration
)

REM Create data directories
if not exist "data\logs" mkdir data\logs
if not exist "data\uploads" mkdir data\uploads
if not exist "data\snapshots" mkdir data\snapshots

REM Start backend
echo Starting VoiceAI Fox Backend...
echo The API will be available at http://localhost:5000
echo The Frontend will be available at http://localhost:8000
echo Press Ctrl+C to stop

python backend/app.py

pause
