@echo off
REM LoadMind Analytics - Windows Startup Script
cd /d "%~dp0"
set PYTHONHOME=
set PYTHONPATH=

echo.
echo ============================================
echo LoadMind Analytics - Flask Backend
echo ============================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo Error: Python is not installed or not in PATH
    echo Please install Python 3.8 or higher from https://www.python.org/
    pause
    exit /b 1
)

echo [OK] Python found

REM Check if virtual environment exists
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
    if errorlevel 1 (
        echo Error: Failed to create virtual environment
        pause
        exit /b 1
    )
    echo [OK] Virtual environment created
)

REM Activate virtual environment
echo Activating virtual environment...
call venv\Scripts\activate.bat
if errorlevel 1 (
    echo Error: Failed to activate virtual environment
    pause
    exit /b 1
)
echo [OK] Virtual environment activated

REM Check if requirements are installed
venv\Scripts\python.exe -m pip list | findstr "Flask" >nul 2>&1
if errorlevel 1 (
    echo Installing dependencies...
    venv\Scripts\python.exe -m pip install -r requirements.txt
    if errorlevel 1 (
        echo Error: Dependency installation failed
        pause
        exit /b 1
    )
    echo [OK] Dependencies installed
) else (
    echo [OK] Dependencies already installed
)

REM Run the Flask app
echo.
echo ============================================
echo Starting LoadMind Analytics...
echo ============================================
echo.
echo Backend: http://localhost:5000
echo Frontend: http://localhost:5000
echo Press Ctrl+C to stop the server
echo.

venv\Scripts\python.exe "%~dp0flask_app.py"

pause
