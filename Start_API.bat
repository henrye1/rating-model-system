@echo off
:: Rating Model API Launcher
:: This script starts only the backend API server

title Rating Model API Server

:: Change to the project directory
cd /d "%~dp0"

echo ========================================
echo Rating Model API Server
echo ========================================
echo.
echo Working Directory: %CD%
echo.

:: Check if production_system.py exists
if not exist "production_system.py" (
    echo ERROR: production_system.py not found!
    echo This script must be in the same folder as production_system.py
    echo.
    pause
    exit /b 1
)

:: Check if requirements are installed
echo Checking dependencies...
python -c "import fastapi, uvicorn" 2>nul
if errorlevel 1 (
    echo.
    echo Dependencies not found. Installing from requirements.txt...
    echo.
    if exist "requirements.txt" (
        pip install -r requirements.txt
        if errorlevel 1 (
            echo.
            echo ERROR: Failed to install dependencies!
            echo Please run: pip install -r requirements.txt
            echo.
            pause
            exit /b 1
        )
    ) else (
        echo ERROR: requirements.txt not found!
        echo Please install manually: pip install fastapi uvicorn pandas numpy
        echo.
        pause
        exit /b 1
    )
)

:: Kill any existing Python processes (optional - comment out if you don't want this)
echo Stopping any existing API servers...
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Rating Model API Server*" >nul 2>&1

echo.
echo ========================================
echo Starting API Server...
echo ========================================
echo.
echo API will be available at: http://127.0.0.1:8000
echo API Documentation: http://127.0.0.1:8000/docs
echo.
echo Press CTRL+C to stop the server
echo ========================================
echo.

:: Start the API server
python -m uvicorn production_system:app --reload --host 127.0.0.1 --port 8000

:: If the server stops, keep the window open
echo.
echo ========================================
echo API Server Stopped
echo ========================================
pause
