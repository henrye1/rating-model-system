@echo off
set ANACONDA_ROOT=C:\Users\APR\anaconda3
set ACTIVATE_PATH=%ANACONDA_ROOT%\Scripts\activate.bat
set PROJECT_DIR=%~dp0

echo ---------------------------------------------------
echo 🚀 STARTING RATING MODEL SYSTEM
echo ---------------------------------------------------

:: 1. Kill any stuck python processes
echo 🔍 Cleaning up old processes...
taskkill /F /IM python.exe /T >nul 2>&1

:: 2. Launch Backend
echo 🛠️ Launching Backend API...
start "BACKEND_SERVER" cmd /k "call %ACTIVATE_PATH% %ANACONDA_ROOT% && cd /d %PROJECT_DIR% && python -m uvicorn production_system:app --reload --port 8000"

:: 3. Wait for backend
echo ⏳ Waiting for API to warm up...
timeout /t 5

:: 4. Launch Frontend
echo 💻 Launching Streamlit UI...
start "FRONTEND_UI" cmd /k "call %ACTIVATE_PATH% %ANACONDA_ROOT% && cd /d %PROJECT_DIR% && python -m streamlit run app.py"

echo ---------------------------------------------------
echo ✅ Done! Check the two new windows for status.
echo ---------------------------------------------------
pause