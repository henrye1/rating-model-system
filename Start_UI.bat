@echo off
:: Rating Model UI Launcher
:: This script starts only the frontend dashboard

title Rating Model Dashboard

:: Change to the project directory
cd /d "%~dp0"

echo ========================================
echo Rating Model Dashboard
echo ========================================
echo.
echo Working Directory: %CD%
echo.

:: Check if app.py exists
if not exist "app.py" (
    echo ERROR: app.py not found!
    echo This script must be in the same folder as app.py
    echo.
    pause
    exit /b 1
)

:: Check if requirements are installed
echo Checking dependencies...
python -c "import streamlit" 2>nul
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
        echo Please install manually: pip install streamlit plotly pandas
        echo.
        pause
        exit /b 1
    )
)

:: Kill any existing Streamlit processes (optional - comment out if you don't want this)
echo Stopping any existing dashboards...
taskkill /F /IM streamlit.exe >nul 2>&1
taskkill /F /IM python.exe /FI "WINDOWTITLE eq Rating Model Dashboard*" >nul 2>&1

echo.
echo ========================================
echo Starting Dashboard...
echo ========================================
echo.
echo Dashboard will open automatically in your browser
echo URL: http://localhost:8501
echo.
echo Press CTRL+C to stop the dashboard
echo ========================================
echo.

:: Start the dashboard
python -m streamlit run app.py

:: If the dashboard stops, keep the window open
echo.
echo ========================================
echo Dashboard Stopped
echo ========================================
pause
