@echo off
set ANACONDA_ROOT=C:\Users\APR\anaconda3
set ACTIVATE_PATH=%ANACONDA_ROOT%\Scripts\activate.bat
set PROJECT_DIR=%~dp0

echo ===================================================
echo    RATING MODEL OPTIMIZATION SYSTEM v2.0
echo ===================================================
echo.

:: 1. Kill any stuck python processes
echo [1/4] Cleaning up old processes...
taskkill /F /IM python.exe /T >nul 2>&1

:: 2. Create output directories if they don't exist
echo [2/4] Setting up directories...
if not exist "%PROJECT_DIR%output\model_registry" mkdir "%PROJECT_DIR%output\model_registry"
if not exist "%PROJECT_DIR%output\scripts" mkdir "%PROJECT_DIR%output\scripts"
if not exist "%PROJECT_DIR%output\generated_scripts" mkdir "%PROJECT_DIR%output\generated_scripts"

:: 3. Launch Backend
echo [3/4] Starting Backend API on port 8000...
start "Rating-API" cmd /k "call %ACTIVATE_PATH% %ANACONDA_ROOT% && cd /d %PROJECT_DIR% && python -m uvicorn production_system:app --reload --host 0.0.0.0 --port 8000"

:: 4. Wait for backend
echo       Waiting 5 seconds for API to initialize...
timeout /t 5 /nobreak >nul

:: 5. Launch Frontend
echo [4/4] Starting Dashboard UI on port 8501...
start "Rating-Dashboard" cmd /k "call %ACTIVATE_PATH% %ANACONDA_ROOT% && cd /d %PROJECT_DIR% && python -m streamlit run app.py --server.port 8501"

echo.
echo ===================================================
echo    SYSTEM STARTED SUCCESSFULLY
echo ===================================================
echo.
echo    API Documentation: http://127.0.0.1:8000/docs
echo    Dashboard:         http://localhost:8501
echo.
echo ===================================================
pause
